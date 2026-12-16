# Final reproducibility audit

**Computational Efficiency of Participant-Level Bootstrap Inference in Repeated-Measures Surveys**
Anna Merkulova and Adilet Bolat · Narxoz University

## Scope and source selection

The supplied GitHub archives matched the remote branch heads at inspection. Only `feat/complete-research-report` (6301eebb73715cc2b6cdb30fac31c90ca1ec4f97) contained both the E2 CLI and the Stage 6 PDF. The hashes of `main` and `feat/synthetic-input-and-repro-fixes` began with 9176759 and a5ebda4. No branches were combined. The local Git baseline used for file comparisons was initialized from the complete archive. Its local HEAD is a comparison snapshot, not the GitHub commit. Use the source fingerprint and dirty status in fresh result bundles.

The current study comprises the E2 CLI, profile, measurement, dataset, analysis and reporting modules, E2 tests, Stage 5 builder and Stage 6 evidence. The E2 documentation also describes an unapproved empirical protocol. The Stage 5 published-aggregate discussion is contextual. The computational experiment uses only fabricated inputs. The PowerShell Stage 6 script builds the manuscript separately. No paper files were regenerated.

Tasks 1–4 include the earlier marker pipeline, load testing and request logs, historical notebook, statistics, Part A artifacts and their regression tests. Their latency table measures a different operation. The earlier README is preserved verbatim at the repository root. The unrelated restaurant archive was excluded.

## Defect and correction

A fresh extraction contains neither the ignored full synthetic input nor the intermediate analysis set. Two subprocess tests passed an output directory while leaving the input root at the checkout. Both stopped at the missing interim CSV. The historical shell wrapper tests before preprocessing, so a previous local run could conceal this fault. Reordering commands would leave direct pytest invocations dependent on local state.

The ten-row demonstration file leaves five retained rows in a single duration group. Combining those rows with archived three-group statistics would be invalid. The new module fixture generates 36 deterministic synthetic records across the three groups, filters one short record through the production loader, then calculates the corpus, RQ2 summary and tests, and RQ3 correlations and regression from the same 35 retained rows. Inputs and each output directory are temporary. Assertions cover the exit code, filenames, physical artifacts, group medians, record counts and rejection of a changed median. No existing test was removed or skipped.

The historical artifact generator now checks grouped summaries, corpus totals and RQ3 counts, derives the plotted slope and sample size, and uses data-dependent text instead of carrying over fixed totals and significance statements. These checks cannot authenticate arbitrary external tables of equal dimensions. Recompute all five tables together. The original historical reports remain intact. Sample fallback in the historical shell wrapper writes to sample-specific directories.

## Measurement review

The scoring module requires two items per condition. Paired analysis removes missing values within a contrast and computes one difference per participant. The fixture exercises seven-condition reshaping. The benchmark uses one Gaussian difference vector per participant count, outside the timer. Its unit of resampling is one participant contribution. The new boundary test compares direct paired sampling with both implementations across 256 + 3 replicates.

Both kernels generate equal seeded index streams, validate indices and retain B estimates. The sequential kernel reduces one row at a time. The vectorized kernel gathers at most 256 rows. Both use batched index storage. The Stage 5 report's O(n) sequential auxiliary-space shorthand omits the retained B means and treats the batch size as fixed. The README states storage explicitly.

The full design crosses four participant counts with three resample counts. Each workload has 20 untimed warm-ups per method, followed by 100 pairs in balanced randomized order. The timer includes index generation. For pair j the common seed is 100042 + j. The error threshold is absolute 1e−12. Each pair contributes one sequential/vectorized ratio. The interval uses 10,000 bootstrap draws of those ratios, seed 42 + n + B, and linear 2.5% and 97.5% quantiles of their medians. Inference on the mean difference uses a separate participant percentile interval.

Peak RSS is sampled in separate workers and includes native memory and interpreter overhead. Additional RSS is the nonnegative excess over pre-kernel RSS. It is a high-water estimate, not a measure of every allocation. The implementation now handles macOS byte units and Windows peak working sets explicitly. Metadata no longer labels an odd number of pairs as exactly balanced.

## Archived evidence

All three evidence CSVs contain the same 12 unique workloads. Their archive-recheck copies match byte for byte. Pair counts, warm-up counts, timing quantiles, interval ordering, physical RSS bounds and numerical-error columns passed consistency checks. All four B = 5,000 timing rows match the rounded manuscript table and README. Archived paired median speedups span 1.040–10.079× with zero reported maximum discrepancy.

The original per-pair logs and Stage 4 benchmark bundle are absent. The Stage 5 report reuses Stage 4 measurements. Neither the duplicate CSVs nor a new run can independently establish the original timing distribution, order, RSS or bootstrap interval. The archived evidence README records a dirty source revision. Generated results stay outside the canonical paths.

## Changed files

| Files | Changes |
|---|---|
| README.md, HISTORICAL_README.md, CITATION.cff | Current topic, authors, questions, interpretation, commands and citation. Preserved historical text. |
| .gitignore, .dockerignore | Protect external releases, identifiers and coded files. Allowlist selected aggregate evidence and test artifacts in the image. |
| Dockerfile, environment.yml | Install the same requirements, use optional build-time CA trust, reduce image layers and reuse the byte-identical sample timing log inside Docker. |
| src/ai_loss_e2_cli.py | Record per-pair timing, order, seed and error. Reject non-finite differences. Correct platform RSS units and balance metadata. |
| scripts/run_all.sh | Respect the selected Python for E2. Isolate fallback sample outputs. |
| scripts/reproduce.py, scripts/verify_bootstrap.py | Fresh output directories, quick and full workflows, archived and per-pair consistency checks. |
| scripts/build_stage5_artifacts.py | Parameterized run directory, actual pair count, measured sizes and memory method in outputs. |
| src/make_paper_artifacts.py, tests/test_paper_artifacts.py | Isolated matched inputs, generated quantities and regression checks. |
| tests/test_ai_loss_e2.py | Independent check of pairing and percentile endpoints across a batch boundary. |
| docs/AI_LOSS_E2_REPRODUCIBILITY.md, docs/FINAL_REPRODUCIBILITY_AUDIT.md | Current entry points, audit and reproduction record. |

## Reproduction and command record

Run from the repository root in an activated environment. The following commands reflect the audit. The original test run used a separate unchanged extraction. The venv was a sibling directory outside the project. On this host, writable Matplotlib and XDG cache directories were selected under /tmp. The runner prints its unique destination.

```bash
git ls-remote --heads https://github.com/adiletbolat-stack/Enviroment.git
python -m venv ../venv
../venv/bin/pip install -r requirements.txt
source ../venv/bin/activate
python -m pip check
python -m pytest -q
python src/load_dataset.py --sample --output ../sample.csv
python -m pytest -q tests/test_paper_artifacts.py::TestScriptReproducibility
python scripts/reproduce.py quick
python scripts/reproduce.py full
python scripts/verify_bootstrap.py archive
diff -qr reports/ieee/stage6_bootstrap/evidence reports/ieee/stage6_bootstrap_build/archive_recheck/evidence
bash -n scripts/run_all.sh
git diff --check
docker build --secret id=ca_bundle,src=/etc/ssl/certs/ca-certificates.crt -t e2-audit .
```

For new runs, substitute a path printed by the runner in `python scripts/verify_bootstrap.py full PATH` or `python scripts/verify_bootstrap.py quick PATH`. Use the Docker commands in README on a host with ordinary public certificate trust. The optional CA bundle was needed for the local proxy. TLS verification remained enabled. Conda points to the same requirements file. Direct pins do not guarantee a complete transitive lock.

## Execution issues and scope

The first Docker build could not validate the proxy certificate. The first direct full benchmark invocation (`python -m src.ai_loss_e2_cli --mode benchmark --output results/ai_loss_e2/audit-full`) failed at save time when the Docker storage driver exhausted the disk. Those measurements were discarded. The local build cache was cleared and compilation packages and redundant ownership changes were removed. An early quick run reached the verification step while its script was still being prepared. The completed runner was then executed afresh.

No empirical profile was enabled. Only the pre-existing automated guard tests exercise rejection paths. The external data directory contains the manifest template only. Filename, credential-pattern and tracked-data checks found no private release or live credential. Public author contact details remain in the historical material and paper. Pattern checks cannot guarantee absence of every secret, particularly inside binary files. No external publication, push or merge was performed.

## Verified results

| Check | Outcome |
|---|---|
| Unchanged extraction, Linux Python 3.12.14 | 77 passed, 2 failed in 17.57 s. Both failures were in TestScriptReproducibility. |
| Focused rerun of both failing cases | 2 passed |
| Updated project, fresh pip environment | pip check found no broken requirements. 81 passed in 25.93 s with zero skips. |
| Fixture | 24 eligible synthetic participants, parity check passed. Also verified via the Bash profile. |
| Quick | Two cases, four pairs each, zero maximum difference. |
| Full | 12 cases, 1,200 pairs and 480 warm-up kernel calls, zero maximum difference. All 24 memory workers returned measurements. |
| README and preservation | 32 local links resolved. All files from the source archive were retained. Data, notebooks, historical results and reports matched their original bytes. |
| Paper integrity | SHA-256 42822b60b1a0ff340b0f7af9f8f430e879d91b8bd938d153f20c76ad4e12cdc6 |

The full verification run used Linux Python 3.12.14 and source fingerprint `fee552a9ee1bce1483d866290f742ac971385287ce0052702186f2dfaacd1679`. The paired timing CSV has 1,200 rows. The verifier checked the full grid, ordered seeds, 50 starts per method, timing medians, IQRs, p95s, speedup medians, 95% bounds, maximum errors and memory summaries. Speedup ranged from 1.061× to 7.256×. Peak RSS was 163.52–170.45 MiB sequentially and 163.52–180.48 MiB with vectorization. Additional RSS was 21.70–30.11 and 22.13–39.12 MiB, respectively. Other work, including Docker builds and tests, ran on the same host. These are functional verification results under variable load. Use the original evidence for manuscript claims.

### Full verification run by workload

The following values come from the new log. All times are milliseconds. The last column is the median of paired speed ratios with its 95% percentile interval.

| Participants | B | Sequential | Vectorized | Speedup [95% CI] |
|---:|---:|---:|---:|---:|
| 100 | 1000 | 4.14 | 0.60 | 6.966 [6.758, 7.473] |
| 100 | 5000 | 20.83 | 3.04 | 6.938 [6.689, 7.332] |
| 100 | 10000 | 53.34 | 7.46 | 7.256 [6.861, 7.659] |
| 500 | 1000 | 8.38 | 3.21 | 2.688 [2.627, 2.742] |
| 500 | 5000 | 34.07 | 13.29 | 2.645 [2.562, 2.748] |
| 500 | 10000 | 65.35 | 24.22 | 2.593 [2.500, 2.675] |
| 1000 | 1000 | 7.49 | 3.99 | 1.911 [1.870, 1.935] |
| 1000 | 5000 | 46.17 | 24.02 | 1.923 [1.866, 2.007] |
| 1000 | 10000 | 89.79 | 46.95 | 1.952 [1.872, 1.998] |
| 5000 | 1000 | 31.71 | 28.94 | 1.094 [1.068, 1.122] |
| 5000 | 5000 | 164.00 | 148.10 | 1.135 [1.112, 1.155] |
| 5000 | 10000 | 325.52 | 298.38 | 1.061 [1.039, 1.111] |

## Distribution checks

A separate ZIP extraction without an interim CSV, ignored runs or Git metadata passed `python -m pytest -q` (81 passed in 15.02 s) and `python scripts/verify_bootstrap.py archive`. Running `bash scripts/run_all.sh --sample` there completed all four historical steps. The historical sample has limited group coverage and cannot be used as input for a three-group paper. The isolated command `bash scripts/run_all.sh --profile ai_loss_e2 --mode fixture --output results/ai_loss_e2/checks/shell` also completed.

The separate Bootstrap-verification.zip contains the new quick and full outputs, including the two result bundles per run, paired timing CSVs, summaries and figures. Extract it outside the checkout. Both extracted runs passed verification. All ten PNGs passed an image integrity check and all ten PDFs had valid headers and end markers. These file checks do not constitute visual review.

```bash
python scripts/verify_bootstrap.py full ../verify-zip/full-i2z5il8q
python scripts/verify_bootstrap.py quick ../verify-zip/quick-6wlc8ru7
```

## Additional integrity checks and limits

The 12 full and two quick benchmark CSV records matched their JSON bundle records field by field after decoding nested fields and using round-trip float parsing. The verification archive preserves the actual measurements. It is distributed separately to avoid committing local benchmarks.

A clean checkout of the original branch was used for patch verification. Apply the patch only to the original revision, with a clean working tree. The ZIP already contains the edits. The original README uses Markdown hard breaks on three author lines. Git may flag those preserved spaces when applying the copy to HISTORICAL_README.md.

```bash
git clone --depth 1 --single-branch --branch feat/complete-research-report https://github.com/adiletbolat-stack/Enviroment.git ../checkout
cd ../checkout
git apply --check /path/to/Enviroment.patch
git apply /path/to/Enviroment.patch
python -m pytest -q
python scripts/verify_bootstrap.py archive
```

The Docker storage driver copies complete layers. An intermediate image built successfully but the container ran out of space at creation. Installing in one layer resolved that problem. The next Docker test found one missing historical input, data/processed/measurements.csv (80 passed, one failed). The final allowlist includes this specific synthetic request timing file. The final image uses available wheels and omits Git, so the source fingerprint remains important. BuildKit is required for the optional CA mount.

Windows PowerShell, native macOS, Conda installation, the LaTeX build and a separate full Docker timing run were not executed. The historical full synthetic input and original pair logs were unavailable. No empirical claims, secret-scanner certification or grading guarantee follows from these checks.

## Final Docker and Git checks

The patched GitHub checkout passed 81 tests in 14.59 s with no skips. The final Linux container based on Python 3.11.9 passed pip check at build time and all 81 tests in 13.50 s without skips. The named-volume quick run processed 24 fixture participants, completed both workloads, generated artifacts and verified both summaries with zero maximum error.

```sh
docker run --rm e2-audit python -m pytest -q
docker run --rm -v e2-checks:/workspace/results e2-audit python scripts/reproduce.py quick
```

## Final test-suite reconciliation — 2026-12-16

This section supersedes earlier test-count statements above for the current AI Loss E2 checkout. The repository owner reported a pre-patch Docker run of **78 passed, 20 failed, 3 skipped** in 28.19 seconds. Failures were confined to `tests/test_paper_artifacts.py` and `tests/test_task3.py`. The owner also reported that the independent evidence verifier passed all **16/16 SHA-256** checks and confirmed **7** descriptive summaries, **6** paired contrasts, and **54** bootstrap sensitivity combinations. These are owner-reported pre-patch results, not a fresh run by this agent.

Test disposition:

| Module/tests | Disposition | Reason and coverage retained |
|---|---|---|
| `tests/test_paper_artifacts.py` (28 tests) | REMOVE | Every test validates the retired synthetic manuscript package: `reports/formulas.tex`, `reports/tables.tex`, `reports/paper_section_4.md`, old study figures, synthetic RQ2 tables, or the historical generator's outputs. The final AI Loss E2 paper and its results are a separate research scope. Canonical aggregate consistency/checksums and empirical figure regeneration remain covered by `tests/test_public_evidence.py`; empirical analysis, privacy, and inference remain covered by `tests/test_ai_loss_e2.py`. |
| Canonical aggregate integrity and figure-regeneration requirements | MIGRATE | These requirements are exercised against the final empirical bundle by the retained `tests/test_public_evidence.py`, which verifies checksums/table consistency and regenerates the three empirical figures in a temporary directory. |
| `test_vectorized_author_aggregation_matches_rowwise_baseline` | KEEP | It compares two implementations of the retained historical author aggregation on generated input and has no dependency on removed files. |
| `test_warmup_is_filtered_and_failures_remain_in_error_rate` | KEEP | It validates the retained request-log parser with a temporary fixture and no checked-in dataset. |
| `test_bootstrap_intervals_are_reproducible_for_paired_comparison` | KEEP | It checks deterministic historical request-log aggregation using a temporary paired fixture. |
| `test_checked_in_summary_and_load_summary_match_tracked_sources` | REMOVE | The paired sample JSONL exists, but the required load-test measurements and `data/processed` summary CSVs are absent. These request-latency summaries are a separate historical workload and cannot be substituted with AI Loss E2 results. |
| `test_figures_exist_as_pdf_and_300_dpi_png` | REMOVE | It depends on the same absent Task 3 processed summaries/measurements. Canonical empirical figure regeneration remains tested independently from the aggregate result bundle. |
| `test_notebook_is_executed_without_absolute_paths_or_errors` | REMOVE | The notebook executes the retired request-log analysis and depends on absent load-test and `data/processed` artifacts. Its old cached outputs are not a reproduction workflow for the current empirical project. |
| `test_readme_comparison_rows_are_derived_from_summary_csv` | REMOVE | It ties a historical Task 3 README table to the absent `data/processed/metrics_summary.csv`. The README now identifies the table as archived context whose source files are not included. |

No assertion was weakened, no skip/xfail was added, and no expected empirical estimate or evidence checksum was changed. The Docker build context no longer allowlists the retired paper artifacts or Task 3 processed CSVs. `pytest.ini` has no artifact-specific configuration. The current empirical tests still cover screening, missingness, scoring, paired inference, bootstrap equivalence and deterministic indices, Holm correction, effect sizes, sensitivity, disclosure controls, aggregate evidence, figure regeneration, and reproducibility-related CLI behavior.

**Historical status at the time of the legacy-test patch:** post-patch pytest, official numeric bundle-consistency verification, and figure regeneration had not yet been confirmed by the agent. A read-only PowerShell check then confirmed artifact hashes and row counts only. This interim status has since been superseded by the owner-performed validation recorded in the dated section at the end of this document. The commands used for that validation were:

```powershell
docker build -t ai-companion-markers .
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m pytest -q -rs
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python scripts/verify_evidence.py
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python scripts/verify_evidence.py --regenerate-figures --figure-output-dir /tmp/ai-loss-e2-public-verification-figures
```

The figure command writes to a container temporary directory and does not overwrite canonical `evidence/empirical/` figures. The owner-reported numeric consistency result (16 checksums plus 7/6/54 consistent values) predates the legacy-test cleanup patch; the post-patch local check at that time confirmed hashes and row counts only.

## Latest owner-performed validation — 2026-12-16

The repository owner subsequently reported the following successful execution on the current project state. These are owner-provided results and were not independently rerun for this documentation patch:

- Docker image build: **SUCCESS**, 156.5 seconds.
- Pytest: **69 passed, 0 failed, 0 skipped**, 20.94 seconds.
- Official aggregate evidence verifier: **16/16 SHA-256 checksums match**.
- Aggregate numerical consistency: **PASS** for 7 descriptive summaries, 6 paired contrasts, and 54 sensitivity combinations.
- Figure regeneration: **SUCCESS**, six output files in `results/public_verification/figures`.

This verifies the retained test suite and public aggregate evidence bundle at the time reported. It does not establish a fresh full respondent-level reproduction from `data/external/data.csv` or independent verification of a public remote repository. Earlier test counts and the pre-patch 78/20/3 result above remain historical records.
