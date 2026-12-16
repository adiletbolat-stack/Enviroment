# AI Loss E2 Reproducibility

**Historical guide (pre-execution, 2025-12-15):** The Stage 4 procedure and its statements below that empirical execution was blocked and no real records were analyzed describe the state before the Stage 4/5 analysis. They are retained as historical instructions and do not describe current technical status. Current empirical results are recorded in [Stage 4](empirical_revision/STAGE_4_EMPIRICAL_RESULTS.md) and [Stage 5](empirical_revision/STAGE_5_ROBUSTNESS_REPORT.md); current technical readiness and unresolved external questions are documented in the [profile](../configs/profiles/ai_loss_e2.yaml) and [governance record](empirical_revision/DATA_GOVERNANCE.md).

For the final computational study, follow the [current README](../README.md) and [audit](FINAL_REPRODUCIBILITY_AUDIT.md). Run `python scripts/reproduce.py quick` or `python scripts/reproduce.py full` from the repository root. Each command creates a fresh directory, generates the tables and figures, and verifies the paired logs. The older direct commands below can reuse output paths. Keep them separate from preserved runs.

## Earlier Stage 4 procedure

Run all Python, pytest and Jupyter commands in the pinned `ai-companion-markers` image, Python 3.11.9. Use PowerShell from the repository root. The PowerShell host commands below query Docker metadata only; Python runs in the container.

```powershell
$imageId = docker image inspect --format '{{.Id}}' ai-companion-markers
docker run --rm -e AI_LOSS_DOCKER_IMAGE_ID=$imageId -v "${PWD}:/work" -w /work ai-companion-markers bash scripts/run_all.sh --profile ai_loss_e2 --mode fixture
docker run --rm -e AI_LOSS_DOCKER_IMAGE_ID=$imageId -v "${PWD}:/work" -w /work ai-companion-markers bash scripts/run_all.sh --profile ai_loss_e2 --mode benchmark --participants 100,500,1000,5000 --replicates 1000,5000,10000 --warmup-runs 20 --measured-runs 100
docker run --rm -e AI_LOSS_DOCKER_IMAGE_ID=$imageId -v "${PWD}:/work" -w /work ai-companion-markers python -m pytest -q -rs
```

The benchmark creates fabricated participant vectors before timing, executes 20 warm-ups per implementation and 100 balanced paired measured runs per scenario, with identical seeded resampling indices within each pair. Kernel timing includes resampling-index generation but excludes participant-vector generation. Median, IQR, p95, paired median speed ratio with a percentile 95% CI, equivalence error, and isolated-process peak RSS are recorded. Memory profiling runs separately from latency measurements. `resource.getrusage(RUSAGE_SELF).ru_maxrss` in an isolated subprocess captures process RSS including NumPy-native allocations; records include absolute peak RSS, baseline RSS and additional high-water RSS. A memory-profile failure remains explicit in that scenario's output.

Defaults are 100, 500, 1,000 and 5,000 participants; 1,000, 5,000 and 10,000 resamples; seed 42; batch size 256. The vectorized implementation processes bounded index batches and does not change the bootstrap estimator. All result files are below ignored `results/ai_loss_e2/{fixture,benchmark}/` paths. These workloads use generated values and are not estimates of real-data runtime.

Each result bundle records Git HEAD if available, dirty status if available, a SHA-256 fingerprint of the E2 source/config inputs, configuration checksum, Python and package versions, platform, CPU model and visible count, cgroup CPU/RAM limits, visible system RAM, random seed, and Docker image identifier when supplied through `AI_LOSS_DOCKER_IMAGE_ID`. A dirty tree is recorded as dirty; the HEAD value is not represented as the exact source revision. If Git metadata is unavailable inside the image, the fingerprint remains available and the Git fields are null.

The empirical command form remains intentionally blocked:

```powershell
docker run --rm -e AI_LOSS_DOCKER_IMAGE_ID=$imageId -v "${PWD}:/work" -w /work ai-companion-markers bash scripts/run_all.sh --profile ai_loss_e2 --mode empirical --input /authorized/local/e2_deidentified.csv --manifest /authorized/local/e2_manifest.json
```

No real records were opened for this stage. Enabling the empirical profile requires human approval documents, approved protocol/schema, a privacy-reviewed de-identified release and matching SHA-256, resolved source eligibility derivations, and approved aggregate disclosure rules. The template manifest cannot authorize execution.
