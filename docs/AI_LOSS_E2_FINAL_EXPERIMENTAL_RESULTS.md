# Stage 5 Final Experimental Results

**Historical Stage 5 snapshot:** This document predates the completed Stage 4/5 observable-cohort empirical analysis. Its statement below that no respondent-level empirical analysis was run and its synthetic engineering results describe the earlier Stage 5 scope. Current empirical results are in [Stage 4](empirical_revision/STAGE_4_EMPIRICAL_RESULTS.md) and [Stage 5 robustness report](empirical_revision/STAGE_5_ROBUSTNESS_REPORT.md). Latest owner-performed technical validation is recorded in the [final reproducibility audit](FINAL_REPRODUCIBILITY_AUDIT.md); it does not establish fresh full respondent-level reproduction.

**Scope:** published aggregate evidence plus the completed synthetic-workload engineering experiment. No respondent-level empirical analysis was run.

## Published aggregate evidence

The publisher abstract reports that Replika users anticipated mourning loss of their AI companion more than other technologies, with standardized effects `d = 0.32–0.57`. It also summarizes seven surveys with 1,452 respondents overall; that total is not the E2 paired-analysis sample size. The abstract additionally reports natural-experiment changes in negative posts of +24.7 percentage points for Replika (95% CI 20.1–29.2) and +13.0 points for ChatGPT (95% CI 10.8–15.2), comparative effects for sadness (`d=2.67` versus `1.41`) and negative mental health (`d=1.72` versus `0.63`), and a closeness effect versus friend (`d=0.47`). These are directly reported publication summaries, not estimates recalculated here; the natural-experiment and closeness outcomes are not the E2 mourning contrasts.

The abstract does not provide the E2-specific paired sample size, contrast-specific test statistics, standard errors, or exact p-values. The underlying definition of the reported `d` range was not extractable from the abstract, so this project does not equate it with protocol paired `d_z`.

No exact p-values, paired covariance, E2 contrast-specific degrees of freedom, or standard errors were extracted. We therefore did not derive any E2 test, confidence interval, Holm adjustment, standard error, or participant bootstrap from the aggregate summary. [`supported_derived_statistics.csv`](../results/ai_loss_e2/stage5/tables/supported_derived_statistics.csv) records that no paired quantities are derivable from the extracted evidence. The published versus proposed estimand comparison is in [`published_vs_proposed_methodology.csv`](../results/ai_loss_e2/stage5/tables/published_vs_proposed_methodology.csv).

## Engineering experiment

Stage 4's complete 12-scenario benchmark is reused without rerunning it. It compares the sequential and bounded-batch vectorized implementations of the *same participant-level bootstrap mean-difference step* on generated vectors. There were 20 warm-ups per implementation and 100 paired timed measurements per scenario. The scenario matrix was `n = {100, 500, 1,000, 5,000}` participants and `B = {1,000, 5,000, 10,000}` bootstrap resamples. Timed regions include resampling-index generation and exclude fabricated vector construction. Memory was measured in isolated subprocesses using process peak RSS, including NumPy native allocations.

Across 12 scenarios, maximum absolute numerical difference was 0.0. Median paired speedup ranged from 1.04x to 10.08x; it was 1.04–1.07x at `n=5,000`. At `n=100`, it was 8.38–10.08x depending on resample count. These timings do not estimate survey-analysis runtime. The measured reduction in relative speedup is consistent with the two approaches approaching the cost of gathering and reducing larger participant vectors. Cache pressure, memory bandwidth, allocation, and indexing overhead are plausible mechanisms only; no profiler evidence isolates a cause.

Across all memory subprofiles, absolute worker-process peak RSS was 164.91–173.12 MiB. Additional RSS above worker baseline was 21.02–29.25 MiB for sequential execution and 21.34–29.30 MiB for vectorized execution. At the largest measured workload, the vectorized additional RSS was 29.30 MiB.

The benchmark and memory tables are in [`benchmark_comparison.csv`](../results/ai_loss_e2/stage5/tables/benchmark_comparison.csv) and [`memory_comparison.csv`](../results/ai_loss_e2/stage5/tables/memory_comparison.csv). Numerical comparisons are in [`numerical_equivalence.csv`](../results/ai_loss_e2/stage5/tables/numerical_equivalence.csv). Figures are available as vector PDF and 300-DPI PNG: [`speedup_vs_participant_count`](../results/ai_loss_e2/stage5/figures/speedup_vs_participant_count.pdf) and [`runtime_scaling`](../results/ai_loss_e2/stage5/figures/runtime_scaling.pdf).

## Complexity from the implementation

Let `n` be the participant count, `B` the number of bootstrap resamples, and `q` the maximum resample rows per index batch (currently 256). Every replicate draws `n` participant indices and computes one mean. Both implementations therefore take `O(Bn)` time. The code generates and retains bootstrap means for percentile calculation, so both require `O(B)` output memory. The shared index generator holds at most `O(qn)` indices at once. The sequential path reduces one row at a time and has an `O(n)` gather temporary; the vectorized path gathers and reduces a batch with an `O(qn)` temporary. Total auxiliary memory is therefore `O(B+qn)` for both (and `O(B+n)` with fixed `q`), with larger constants for vectorized batch gathers. It does not allocate a `B × n` index matrix.

Vectorization changes constants through fewer Python-level iterations and batched NumPy operations, not the asymptotic order. The vectorized method was numerically identical under the measured inputs, but it cannot be assumed faster for every `n`, `B`, platform, or memory regime.

## Reference-method comparison and limitations

The proposed protocol's primary estimand is the mean paired difference `M(i, AI) - M(i, comparison)`. The source script's reference method is a long-row Type-I ANCOVA with frequency entered before entity and no participant-cluster covariance; it is not the same estimand. The Python port is source-code-based and has not been checked for numerical parity with R. The port also omits source-script assumption diagnostics and eta-squared confidence intervals. No ranking of methods by p-value is made.

The aggregate publication range is too coarse to reproduce the six protocol contrasts or test whether the proposed secondary estimand agrees with the published analysis. The aggregate table should be expanded only if exact compatible values can be extracted from the official article/supplement with provenance. The main text should make clear that the engineering workload is synthetic and that respondent-level protocol v1.1 remains draft and unapproved.

## Reproducibility record

- Git HEAD reported by the Stage 4 benchmark: `eeadcbdb01bf772f4254b168ac01dabfe7d34673`.
- Benchmark working-tree state: dirty; the recorded HEAD is not the tested source revision.
- Source fingerprint: `ffed1e440e8405799525c3de6700a47a6d7ffd13fdb0faf1789b8672cc794756`.
- Config SHA-256: `f0db8c3d64b14b3137ae5ada0e24ff183147a3a8d736c33ac96d1b6bad41fa91`.
- Protocol SHA-256: `4617159cabb92f2361aee8aff4f871069ed3a6fe9c2034d4600e34f207157c4a`.
- Docker image: `ai-companion-markers`, ID `sha256:a313c9c4769e2b894ab8fded6621a62b3ae9fafe283869add800286ce237bb3b`.
- Environment: Docker Desktop Linux engine on WSL 2; 8 visible CPUs (Intel Core i5-9300H); 7.68 GiB visible RAM; no cgroup CPU/RAM limits; Python 3.11.9; NumPy 1.26.4; pandas 2.2.1; SciPy 1.12.0; statsmodels 0.14.1; PyYAML 6.0.1.
- Random seed: 42; bounded vectorized batch size: 256.
- Benchmark command: see [`AI_LOSS_E2_REPRODUCIBILITY.md`](AI_LOSS_E2_REPRODUCIBILITY.md).
- Current available data: only a manifest template under `data/external/`; no participant file or approval evidence.

The full Docker test suite passed: **79 passed in 18.84 seconds**. Stage 4 also recorded 79 passed, with no skips or warnings.
