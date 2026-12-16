# AI Loss E2 Stage 5 Execution Report

**Historical Stage 5 snapshot:** The status below describes the available-data assessment before the subsequent observable-screening analysis. The statements that the profile was draft and empirical execution disabled are historical, not current. Completed results are in [Stage 4](empirical_revision/STAGE_4_EMPIRICAL_RESULTS.md) and [Stage 5 robustness](empirical_revision/STAGE_5_ROBUSTNESS_REPORT.md). External licensing/reuse, consent compatibility, provenance, privacy basis, and institutional ethics remain unresolved or unverified; no approval is inferred.

**Status:** Completed to the extent supported by currently available evidence. The strongest valid route is Path B aggregate evidence plus the already completed Path C engineering benchmark. Path A respondent-level execution remains closed. No respondent values were read, downloaded, analyzed, or reproduced.

## 1. Available-data decision

The publisher states that data and code supporting the article are available through the public GitHub repository. Repository documentation says the survey releases are de-identified and that direct identifiers and free-text responses are removed. The E2 folder publicly lists `data.csv`, `e2.R`, and `process.R`. These facts establish availability, but do not by themselves establish this project's reuse rights, privacy basis, or institutional approval. The repository root listing reviewed had no visible license notice, and the article's rights statement distinguishes the publication rights from dataset rights. We therefore did not treat public hosting or article access as permission to process respondent records.

The local `data/external/` folder contains only a manifest template; no respondent release, data-use record, privacy review, protocol approval, or population/eligibility decision was present. The profile is still draft and empiricism disabled. Details and supporting references: [`AI_LOSS_E2_AVAILABLE_DATA_DECISION.md`](AI_LOSS_E2_AVAILABLE_DATA_DECISION.md).

## 2. Selected route and final contribution

- **Path B:** limited secondary analysis of published aggregate evidence. The publisher abstract reports anticipated-mourning effects in the range `d=0.32–0.57`, seven surveys and 1,452 participants overall, plus summary statistics for separate update natural experiments. The 1,452 is not E2's analysis `n`. Exact E2 paired statistics were not extracted, so no new E2 statistical quantities were derived.
- **Path C:** computational evaluation of the sequential and bounded-batch vectorized bootstrap implementations using fabricated values. Stage 4's full matrix was reused; no costly benchmark matrix was repeated.
- **Path A:** not used. Human approval, privacy-reviewed release, custodian derivations, source/pin confirmation, and protocol approval remain unavailable.

Recommended scope is a reproducible computational-method paper informed by published AI-companion mourning evidence. This project makes no new behavioral claim and does not claim reproduction of the original E2 analysis.

## 3. Methodology status

Protocol v1.1 remains a proposal requiring researcher approval, not a preregistration. It retains the primary two-item anticipated-mourning composite, six paired mean-difference contrasts, paired t-tests and `d_z`, marginal t intervals, participant percentile bootstrap (`B=5,000`, seed 42), Holm correction at 0.05, Wilcoxon and Friedman sensitivities, and exploratory participant-aware frequency analysis. No ordinal mixed model was introduced. Exact planned rules are in [`AI_LOSS_E2_ANALYSIS_PROTOCOL.md`](AI_LOSS_E2_ANALYSIS_PROTOCOL.md).

The source ANCOVA and proposed paired estimand differ. R/Python numerical parity was not established, and no claim of original-study reproduction is made. The reference port does not implement source-script assumption diagnostics or eta-squared confidence intervals.

## 4. Analyses and results performed

No new respondent-level or participant-statistic analysis was performed. Published evidence extraction is limited to quantities directly stated in the publisher's abstract. The output table labels each result's scope and missing quantities: [`published_aggregate_evidence.csv`](../results/ai_loss_e2/stage5/tables/published_aggregate_evidence.csv).

The reused engineering experiment covered 12 scenarios (`n=100, 500, 1,000, 5,000`; `B=1,000, 5,000, 10,000`), 20 warm-ups per implementation and 100 paired measurements per scenario. Maximum absolute numerical difference was zero in every scenario. Median paired speedup was 8.38–10.08x at `n=100`, and 1.04–1.07x at `n=5,000`. Absolute peak RSS was 164.91–173.12 MiB; additional RSS was 21.02–29.25 MiB sequential and 21.34–29.30 MiB vectorized. All values come from fabricated workloads, not respondent data.

The measured decline in relative speedup at larger `n` is observed; a dominant memory-bandwidth, cache, allocation, or indexing bottleneck has not been causally established. Both algorithms remain `O(Bn)` in time. Sequential auxiliary memory is `O(n)`; vectorized memory is `O(qn+B)` for bounded batch `q=256` and retained bootstrap means.

Engineering tables and publication-ready figures are under [`results/ai_loss_e2/stage5/`](../results/ai_loss_e2/stage5/). The bundle includes the aggregate evidence table, explicit unsupported-derived-statistics record, published-versus-proposed methodology comparison, benchmark comparison, memory comparison, numerical equivalence table, speedup figure, and runtime scaling figure. Published aggregate, engineering, fixture, and empirical outputs are separated. No fixture behavioral output was placed in the paper evidence table.

## 5. Reproducibility and environment

The reused benchmark records Git HEAD `eeadcbdb01bf772f4254b168ac01dabfe7d34673`, dirty=true, working-source fingerprint `ffed1e440e8405799525c3de6700a47a6d7ffd13fdb0faf1789b8672cc794756`, image ID `sha256:a313c9c4769e2b894ab8fded6621a62b3ae9fafe283869add800286ce237bb3b`, config SHA `f0db8c3d64b14b3137ae5ada0e24ff183147a3a8d736c33ac96d1b6bad41fa91`, and protocol SHA `4617159cabb92f2361aee8aff4f871069ed3a6fe9c2034d4600e34f207157c4a`. Environment was Docker Desktop/WSL 2, 8 CPUs (Intel Core i5-9300H), 7.68 GiB visible RAM, no cgroup limits, Python 3.11.9, NumPy 1.26.4, pandas 2.2.1, SciPy 1.12.0, statsmodels 0.14.1, PyYAML 6.0.1. Seed 42 and vectorized batch 256.

The artifact generator is `scripts/build_stage5_artifacts.py`; run it in the project's Docker image as shown in the reproducibility guide. The final full Docker suite passed: **79 passed in 25.58 seconds**. Stage 4 also recorded 79 passed, with no skips or warnings.

## 6. Remaining limits and paper recommendation

Exact E2 contrast statistics and uncertainty are not present in the accessible aggregate extract; no independent aggregate calculations can be defended from the abstract summary. The pinned source commit relationship with current `main` was not independently confirmed in this pass. Public dataset availability is not a project-specific reuse authorization. A human-approved protocol, applicable institutional privacy determination, exact permitted release, and custodian decisions would be required for future Path A work.

Recommended title: *Numerical Equivalence and Runtime Scaling of Participant-Level Bootstrap Inference: A Reproducible Framework Informed by Published AI Companion Mourning Evidence*.

See [`AI_LOSS_E2_PAPER_EVIDENCE_MAP.md`](AI_LOSS_E2_PAPER_EVIDENCE_MAP.md) for claim-to-evidence boundaries and a proposed Introduction, Methodology, Results, Discussion, and Conclusion structure.
