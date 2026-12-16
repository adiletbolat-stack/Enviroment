# Computational Efficiency of Participant-Level Bootstrap Inference in Repeated-Measures Surveys

**Anna Merkulova and Adilet Bolat** · Narxoz University · Research Methods (SCOM3001)

[Final IEEE paper](reports/ieee/stage6_bootstrap/main.pdf) · [Overleaf archive](reports/ieee/stage6_bootstrap_overleaf.zip) · [Response to Reviewers](docs/Response_to_Reviewers_P352.md) · [Source code](src/analysis/bootstrap.py) · [Experimental evidence](reports/ieee/stage6_bootstrap/evidence/) · [Reproduction instructions](docs/AI_LOSS_E2_REPRODUCIBILITY.md) · [Automated tests](tests/) · [Research limitations](#limitations) · [Reproducibility audit](docs/FINAL_REPRODUCIBILITY_AUDIT.md)

## Abstract

A repeated-measures survey records several responses from each participant. Resampling individual responses can break the pairing that defines a within-person contrast. This study compares two implementations of a bootstrap for the mean paired difference. Both sample entire participant contributions with replacement. Across 12 archived workloads, all replicate means agreed exactly. The largest median speedup was 10.08×. At 5,000 participants it fell to 1.04–1.07×.

**All workloads are synthetic.** Generated differences represent controlled computational inputs. They provide no evidence about the psychology or behaviour of real users.

## Research problem and research questions

The computational cost of repeated resampling can limit uncertainty estimation. The study asks whether batching reduces this cost while preserving the estimator.

1. **RQ1.** Does bounded-batch vectorization preserve the numerical results of sequential participant-level bootstrap inference?
2. **RQ2.** To what extent does vectorization improve bootstrap execution time?
3. **RQ3.** How do sample size and resample count affect computational efficiency and memory consumption?

## Scientific contributions

- A direct comparison using the same index stream for both implementations.
- A paired timing design with separate process-level memory measurements.
- Machine-readable evidence that distinguishes numerical agreement from hardware-dependent performance. New runs retain the paired observations needed to audit speedup intervals.

## Sequential baseline and vectorized method

For a given contrast, retain complete pairs and compute one difference per participant, \(d_i = x_i-y_i\). Each replicate draws \(n\) participant indices independently with replacement and averages the selected differences. Repeated indices repeat the entire contribution. The fixture exercises scoring, within-person pairing and wide-to-long conversion. The timed experiment starts with a generated difference vector.

The [sequential kernel](src/analysis/bootstrap.py) loops over index rows and computes one NumPy mean per replicate. The vectorized kernel gathers up to 256 rows and reduces along the participant axis. Both consume batched indices and return all B means. Both take O(Bn) time and store O(B + 256n) values with this implementation. Vectorization also materializes a batch of selected values.

## Experimental design

| Parameter | Full experiment |
|---|---|
| Participants n | 100, 500, 1,000, 5,000 |
| Resamples B | 1,000, 5,000, 10,000 for each n |
| Randomness | NumPy default generator, seed 42. Pair j uses seed 100042 + j, starting at j = 0 |
| Warm-up and measurement | 20 warm-ups per method, then 100 pairs with 50 starts per method in shuffled order |
| Timing | Wall time from perf_counter, including index generation and excluding vector creation, reporting and memory profiling |
| Equivalence | Maximum absolute difference across replicate means at most 1e−12 |
| Speedup | Median of sequential time divided by vectorized time within each pair |
| Uncertainty | 2.5th and 97.5th percentiles of 10,000 resampled medians of paired ratios |
| Memory | Peak resident set size (RSS) in isolated workers and excess over pre-kernel RSS, in MiB |

The fixture uses 5,000 resamples for participant percentile intervals. The B = 1,000 workload tests runtime only. Its timing interval concerns speedup, a different quantity from the paired mean.

## Repository structure

| Location | Role |
|---|---|
| [CLI](src/ai_loss_e2_cli.py) and [profile](configs/profiles/ai_loss_e2.yaml) | Synthetic execution, measurement and governance |
| [Analysis](src/analysis/), [measurements](src/measurements/), [datasets](src/datasets/) | Resampling, paired inference, scoring and validation |
| [Reporting](src/reporting/) and [Stage 5 builder](scripts/build_stage5_artifacts.py) | Aggregate bundles, tables and figures |
| [Runner](scripts/reproduce.py) and [verifier](scripts/verify_bootstrap.py) | Isolated execution and reconstruction of benchmark summaries |
| [Tests](tests/) | Current methods and historical regression checks |
| [Stage 6](reports/ieee/stage6_bootstrap/) | Manuscript, figures and archived CSV evidence |

## Installation and dependencies

Run commands at the repository root. The [Dockerfile](Dockerfile) targets CPU Python 3.11.9. The [Conda environment](environment.yml) installs the same [pip requirements](requirements.txt). Direct versions are pinned. Transitive dependencies may change.

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/reproduce.py quick
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/reproduce.py full
```

Native Windows execution remains unverified. Docker Desktop with Linux containers provides the reference operating system.

### Docker

The following commands work from a shell with Docker BuildKit. Each run creates a fresh subdirectory on the named volume. To retain the data, keep the volume or copy the directory printed by the runner.

```sh
docker build -t e2-audit .
docker run --rm e2-audit python -m pytest -q
docker run --rm -v e2-checks:/workspace/results e2-audit python scripts/reproduce.py quick
docker run --rm -v e2-checks:/workspace/results e2-audit python scripts/reproduce.py full
```

## Quick start

```sh
python scripts/reproduce.py quick
```

This runs the 24-participant fixture and two workloads (n = 100 and 500, B = 1,000), with one warm-up per method and four measured pairs. Use this profile to check functionality. Four pairs provide little precision for performance estimates.

## Full benchmark reproduction

```sh
python scripts/reproduce.py full
```

The runner creates a unique directory under `results/ai_loss_e2/checks/`, runs the fixture and all 12 workloads, builds the figures and tables, and checks the new summaries against the pair logs. Use `--parent PATH` to select a writable destination. Keep the machine idle for performance comparisons. An interrupted run may leave an incomplete directory.

## Testing

```sh
python -m pytest -q
python scripts/verify_bootstrap.py archive
```

The first command includes the [bootstrap tests](tests/test_ai_loss_e2.py) and [historical artifact tests](tests/test_paper_artifacts.py). The latter construct their own synthetic inputs in temporary directories. No local analysis set is required. The second command checks the archived grid and internal consistency. Original per-pair timings are unavailable.

## Results and figures

The [archived comparison](reports/ieee/stage6_bootstrap/evidence/benchmark_comparison.csv) gives the following results for B = 5,000. Timings are medians in milliseconds.

| n | Sequential | Vectorized | Paired speedup [95% CI] |
|---:|---:|---:|---:|
| 100 | 40.37 | 4.11 | 10.08 [9.29, 10.61] |
| 500 | 49.91 | 17.12 | 2.98 [2.82, 3.15] |
| 1,000 | 67.28 | 37.27 | 1.84 [1.75, 1.91] |
| 5,000 | 238.24 | 224.16 | 1.04 [1.01, 1.07] |

[Runtime scaling](reports/ieee/stage6_bootstrap/figures/runtime_scaling.png) · [Paired speedup](reports/ieee/stage6_bootstrap/figures/speedup_vs_participant_count.png) · [Memory](reports/ieee/stage6_bootstrap/evidence/memory_comparison.csv) · [Equivalence](reports/ieee/stage6_bootstrap/evidence/numerical_equivalence.csv)

In each new run, inspect `benchmark/paired_timings.csv`, `benchmark/bootstrap_benchmark.csv`, and `benchmark/result_bundle.json`. The bundle identifies the seed, environment, configuration and source fingerprint. Git metadata and the optional AI_LOSS_DOCKER_IMAGE_ID depend on availability. Generated plots and tables appear in `stage5/figures/` and `stage5/tables/`. Published aggregate context tables are separate from measured results.

### Separate full verification evidence

The [full verification run](reports/ieee/stage6_bootstrap/evidence/verification_full/) (`benchmark-20261215T123603Z`) contains 1,200 raw paired measurements across the same 12 configurations. Median paired speedup ranged from 1.061 to 7.256 and numerical difference was zero. These measurements are not pooled with the archived series (1.040–10.079). The original per-pair timings are unavailable.

```sh
python scripts/verify_bootstrap.py full reports/ieee/stage6_bootstrap/evidence/verification_full
```

## Limitations

These measurements apply to a paired-mean kernel on one machine at a time. Intervals describe within-run variability. CPU scheduling, memory allocation and library versions affect runtime. Peak RSS includes interpreter and library overhead and can reflect earlier allocations. The design cannot identify a hardware bottleneck or establish interval coverage for a survey population.

## Data and research ethics

Empirical execution remains disabled. The manifest template grants no permission to process data. No respondent release is needed. Keep restricted inputs, approvals and credentials outside the build context. See the [data decision](docs/AI_LOSS_E2_AVAILABLE_DATA_DECISION.md).

## Final IEEE paper

Read [reports/ieee/stage6_bootstrap/main.pdf](reports/ieee/stage6_bootstrap/main.pdf). The [PowerShell paper builder](scripts/build_stage6_paper.ps1) is separate from experiment reproduction. The runner leaves the archived manuscript and evidence unchanged.

## Citation

Merkulova, A., & Bolat, A. *Computational Efficiency of Participant-Level Bootstrap Inference in Repeated-Measures Surveys*. Narxoz University, Research Methods. [Software repository](https://github.com/adiletbolat-stack/Enviroment). Include the revision and run fingerprint when reporting a replication. See [CITATION.cff](CITATION.cff).

## Historical Research Materials

Tasks 1–4 cover earlier data contracts, synthetic marker analyses, request latency and paper artifacts. The [original README](HISTORICAL_README.md), notebooks, historical reports and tests remain available for coursework review. The older profile in [run_all.sh](scripts/run_all.sh) serves those assignments. Use the Python runner above for the current study.

The following Task 3 request-latency results come from the [historical summary](data/processed/metrics_summary.csv). Their workload and units of observation differ from the participant bootstrap.

| Implementation | n measured | Errors (rate) | Median (p25–p75), ms | Median 95% CI, ms | Mean ± SD, ms | p95 (95% CI), ms | p99 (95% CI), ms | Speedup (paired 95% CI) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline (naive row-wise) | 120 | 0 (0.0%) | 1.980 (1.537–2.625) | [1.800, 2.292] | 2.275 ± 0.942 | 4.329 [3.724, 4.994] | 5.128 [4.346, 5.228] | reference |
| Proposed (vectorized) | 120 | 0 (0.0%) | 27.360 (25.381–33.576) | [26.602, 28.726] | 30.787 ± 7.519 | 46.142 [40.714, 50.247] | 56.049 [46.620, 58.741] | 0.074× [0.069, 0.079] |
