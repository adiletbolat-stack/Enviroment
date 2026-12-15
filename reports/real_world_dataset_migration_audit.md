# Real-World Dataset Migration Audit

**Audit stage:** analytical assessment only; no implementation changes proposed here are applied.  
**Repository snapshot:** branch `feat/complete-research-report`, HEAD `eeadcbdb01bf772f4254b168ac01dabfe7d34673` (`Finalize IEEE paper figures, methodology and baseline comparison`, 2026-11-19).  
**Working tree:** clean at audit start.  
**Audit date:** 2026-12-14.

## 1. Executive summary

The repository contains a research pipeline for analyzing manually coded text markers, plus separate synthetic engineering benchmarks. It does **not** contain an identifiable real-world research dataset. `data/coded/` and `data/ids/` contain only `.gitkeep`; the local `data/synthetic/main_dataset.csv` contains 360 records marked by `_SIMULATED` columns and `SYN` identifiers; and the tracked `data/raw/test_run.jsonl` is an engineering benchmark log, not a corpus of human posts. No dataset source URL, DOI, collection manifest, data license, consent/ethics determination, or label-validation results for a real corpus were found.

Consequently, real-world migration is **blocked at dataset identification and access**. Dataset suitability, schema compatibility, missingness, duplicate posts, temporal or author dependencies, label quality, bias, privacy, license, and realistic compute needs cannot be assessed yet. These properties must not be inferred from the synthetic file.

There is no trained machine-learning model in the active research pipeline. It computes hand-coded marker rates and applies inferential statistics. The Task 3 engineering comparison separately compares two implementations of author-level aggregation. A wholesale algorithm replacement is not justified. The likely path, once a documented real corpus is supplied, is to adapt ingestion/schema/quality controls and validate the operationalization and unit of analysis, while retaining the marker-rate formulas and suitable non-parametric methods only if the real data support them.

The existing synthetic research file itself is not tracked by Git (it is ignored), and its generation script is not present in the repository. Thus even the current research-pipeline example is not reproducible from a fresh checkout without that local file. The small tracked sample is synthetic as well.

### Decision summary

| Question | Audit conclusion |
|---|---|
| What can be retained? | Marker-rate arithmetic, schema-validation pattern, author-level aggregation design, statistical/reporting utilities, benchmark tooling as isolated engineering tests, pinned environment manifests, and synthetic fixtures for software tests. |
| What must be adapted? | Dataset loader and column mapping; data provenance and privacy controls; quality/missing-value rules; author/post linkage; codebook and coder-reliability workflow; RQs/hypotheses as warranted by actual fields; analysis scripts and artifacts to distinguish real results from synthetic tests. |
| What must be rewritten? | No algorithm can yet be declared for wholesale rewriting. The ingestion boundary and study-specific data contract will need revision once the dataset is known. A real-data collection/coding pipeline is needed only if the supplied corpus is not already coded. |
| Is the current research objective still valid? | Not decidable without inspecting the real dataset. The current RQ2/RQ3 are measurable only if duration, coded dependence markers, social-avoidance markers, text length, and author linkage are available and defensible. |
| Is the real dataset sufficient? | No real-world research dataset is present in the inspected repository, so sufficiency cannot be assessed. |
| What information is missing? | Dataset artifact or stable access path; source/provenance; license/terms; data dictionary; collection and sampling protocol; unit of observation and author IDs; original text or coding record; coding reliability; ethics/privacy basis; and desired primary estimand. |
| Ready for implementation? | **No.** First provide and document the real dataset or its schema/data dictionary and source/license. Do not replace the configured input with an arbitrary file. |

## 2. Repository state and structure

### Version-control state

- Branch: `feat/complete-research-report`.
- HEAD: `eeadcbdb01bf772f4254b168ac01dabfe7d34673`.
- Working tree was clean at the beginning of this audit.
- No files were modified except this audit report. No commit was created.

### Relevant layout

| Path | Role / observation |
|---|---|
| `src/` | Python loaders, statistical analysis, benchmark harnesses, log processing, figure/report generation. |
| `configs/study.yaml` | Research dataset path, column map, marker definitions, thresholds, duration groups, and output paths. Currently points to a synthetic CSV and sets `synthetic: true`. |
| `configs/config.yaml` | Separate microbenchmark, paired-comparison, load-test, warm-up, and bootstrap settings. |
| `data/synthetic/main_dataset.csv` | Local ignored synthetic research-pipeline input, 360 rows. Not available from a clean Git checkout. |
| `data/sample/sample.csv` | Tracked 10-row synthetic schema/filters demonstration. |
| `data/coded/`, `data/ids/` | Empty except for `.gitkeep`; no real coded table or collection manifest found. |
| `data/raw/test_run.jsonl` | Tracked synthetic paired engineering benchmark log, not raw research data. |
| `data/processed/` | Tracked engineering benchmark/load-test measurements and derived summaries. |
| `results/tables/`, `results/figures/` | Synthetic research-analysis outputs and benchmark figures. These are not evidence from real human-subject observations. |
| `docs/preregistration.md` | RQ2/RQ3, unit of analysis, inclusion criteria, and planned second-coder reliability; registration date remains `TODO`. |
| `docs/data_management.md` | States raw text is local-only, public posts are intended, and IDs should be anonymized. This is a plan, not evidence of a dataset currently present. |
| `docs/limitations.md`, `docs/domain_model.md` | Limitations, threats, and pipeline risk documentation. |
| `codebook/CHANGELOG.md` | Codebook history; inspect/update against any actual dataset before coding. |
| `notebooks/01_data_analysis.ipynb` | Executed Task 3 engineering-benchmark walkthrough, not the research-corpus analysis notebook. |
| `reports/ieee/` | IEEE paper draft currently presents synthetic research-pipeline results with warnings. |
| `tests/` | Tests for tokenization/author pooling, loader/formulas/filters, paper artifacts, and Task 3 benchmark outputs. Tests were inspected but not run during this audit. |
| `requirements.txt`, `environment.yml`, `Dockerfile` | Pinned scientific/Python environment; manifest targets Python 3.11.9. Current benchmark logs record other host runtimes; those are experiment metadata, not proof of the active runtime. |

## 3. Current execution pipelines

The repository has multiple related but distinct paths. They must not be mixed when replacing the research dataset.

### 3.1 Research-question analysis path

```mermaid
flowchart LR
  A[Local ignored synthetic main_dataset.csv<br/>or tracked 10-row synthetic sample] --> B[src/load_dataset.py]
  C[configs/study.yaml<br/>schema, marker columns, filters] --> B
  B --> D[data/interim/analysis_set.csv]
  D --> E[src/stats.py]
  C --> E
  E --> F[results/tables/synthetic_*]
  E --> G[results/figures/synthetic_*]
  F --> H[reports/ieee and paper artifacts]
  G --> H
```

`src/load_dataset.py` reads a CSV, strips `_SIMULATED` from column names, validates selected required fields and numeric non-negative marker counts, recomputes per-1,000 rates from raw counts, applies configured row-level filters, and writes the interim CSV. `src/stats.py` generates RQ2 group summaries/tests and RQ3 correlations/OLS outputs, corpus descriptives, and figures. Output names and watermarks use a synthetic-data convention.

`scripts/run_all.sh --sample` runs tests, loads the 10-row sample, runs `src/stats.py`, then runs the generic microbenchmark `src/benchmark.py`. It does **not** invoke the separate Task 3 paired comparison or the open-loop load test. Without `--sample`, its loader uses `data/synthetic/main_dataset.csv` when that local ignored file exists.

### 3.2 Paired Task 3 aggregation benchmark

```mermaid
flowchart LR
  A[src/bench_rq2.py<br/>seeded synthetic coded rows] --> B[src/benchmark_comparison.py]
  C[src/metrics.py<br/>row-wise author aggregation] --> B
  D[pandas groupby variant<br/>in benchmark_comparison.py] --> B
  B --> E[data/raw/test_run.jsonl<br/>paired run log]
  E --> F[src/process_data.py]
  F --> G[data/processed/measurements.csv<br/>metrics_summary.csv]
  G --> H[src/visualize.py]
  H --> I[results figures, README, notebook]
```

`src/benchmark_comparison.py` constructs one seeded synthetic input via `src/bench_rq2.py`, performs 80 warm-up calls and 120 paired measurements for each variant, alternates execution order within pairs, and records environment and Git metadata. It compares `metrics.author_level` with `vectorized_author_level`, intended to compute the same aggregation. `src/process_data.py` parses JSONL, filters warm-up by phase, preserves failures in error-rate counts, calculates latency summaries and bootstrap intervals, and writes processed CSVs. `src/visualize.py` builds the benchmark plots. The canonical log contains 1,848 synthetic rows as the comparison input is described in `README.md`; it is not the behavioral research dataset.

### 3.3 Separate open-loop load test

`src/load_test.py` generates requests against a local synthetic HTTP service across configured RPS levels and writes `data/processed/measurements_load.csv`; `src/process_data.py` can process this separately. Its metadata sidecar records a different environment from the paired benchmark. The two experiments are not statistically pooled.

### 3.4 Generic microbenchmark

`src/benchmark.py` generates a seeded list of random values and times sorting to find a median. It is a generic timing harness; `src/bench_rq2.py` adapts it to a synthetic RQ2 analysis operation. This benchmark is neither the source nor evaluation of authentic research data.

## 4. Important component inventory

| Component | Responsibility, inputs, outputs, dependencies | Status |
|---|---|---|
| `src/load_dataset.py` (`process_dataset`, `validate_schema_and_types`, `compute_derived_metrics`, `apply_quality_filters`) | CSV + YAML in; validates field presence/types; derives rates and filters rows; interim CSV out. Uses pandas/PyYAML. | Active research ingestion; synthetic suffix/default currently assumed. Adapt for real data. |
| `configs/study.yaml` | Research paths, field mappings, marker lists, filters, duration bins and outputs. | Active, but content is explicitly synthetic/assumption-heavy. |
| `src/stats.py` (`run_rq2_analysis`, `run_rq3_analysis`, descriptives/figures) | Interim table + YAML; Mann–Whitney, Cliff's delta bootstrap, Jonckheere–Terpstra, Spearman, OLS; CSVs/plots out. Uses pandas, NumPy, SciPy, statsmodels when installed, Matplotlib, PyYAML. | Active analysis; methods/estimands need validation against real sample structure. |
| `src/metrics.py` (`count_words`, `author_level`, `rq2_compare`) | Text token counting helper and author-level pooling; Mann–Whitney/Cliff delta for benchmark adapter. Inputs are coded rows; outputs are per-author rates and test summary. Uses NumPy/SciPy. | Active for paired engineering comparison and reusable aggregation. No end-to-end raw-text coder/model. |
| `src/bench_rq2.py` | Seeded simulation of author/group/posts, lognormal word lengths, Pareto post counts, Poisson marker counts, and injected missing/zero edge cases. `GROUP_RATE` explicitly gives true simulated marker means (4, 6, 8 per 1,000). | Test/benchmark fixture. Must remain isolated from empirical evidence. |
| `src/benchmark_comparison.py` | Paired timing of row-wise vs pandas groupby implementation on one synthetic coded input; JSONL log out. Uses NumPy, pandas, YAML and `env_metadata`. | Active engineering benchmark; retain separately. |
| `src/benchmark.py` | Generic adaptive warm-up, timing, summary and log writer around a target function. Generic input is 20,000 seeded random values. | Generic benchmark harness, not a research model. |
| `src/process_data.py` | JSONL validation, warm-up filtering, outlier flags, summaries, bootstrap CIs, load-test processing. Inputs: benchmark logs/CSV; outputs: processed measurement and summary CSV/JSON. Uses NumPy/pandas. | Active engineering post-processing. |
| `src/load_test.py` | Local HTTP server and concurrent request generator; synthetic service response and measurements CSV. | Separate systems/load test. Not needed for corpus migration. |
| `src/visualize.py`, `src/make_figures.py` | Benchmark latency/load plots from processed CSV. NumPy/pandas/Matplotlib/Seaborn/Pillow. | Active benchmark/reporting utilities; research figures are produced separately by `stats.py` / `make_paper_artifacts.py`. |
| `src/make_paper_artifacts.py` | Research tables/figures/section artifacts from configured datasets and derived outputs. | Research reporting; update output provenance and remove synthetic-specific labels only after real results exist. |
| `src/collect.py` | Backward-compatible wrapper calling `load_dataset.main`. | Compatibility shim; likely retain temporarily, remove only after confirming no external references. |
| `src/parse_logs.py` | Legacy-style log parsing helper. | Its active use is not apparent from `run_all.sh` or README quickstart; verify references before removal. |
| `scripts/run_all.sh` | Combined test/sample-or-full synthetic research processing and generic benchmark wrapper. | Active convenience entry point; currently couples unrelated stages and sample mode. Split/parameterize for real-data runs. |
| `scripts/verify_task3_summary.py` | Independent verification of Task 3 benchmark summary against canonical log. | Active verification tool for benchmark path only. |
| `notebooks/01_data_analysis.ipynb` | Explains/visualizes Task 3 paired comparison and separate load test. | Active documentation artifact for engineering results; not a research-data notebook. |
| `tests/test_metrics.py`, `tests/test_pipeline.py`, `tests/test_task3.py`, `tests/test_paper_artifacts.py` | Unit and artifact checks for formulas, schema, filters, benchmark log summaries, figures and paper labels. | Existing regression guardrails; not run in this read-only audit. |

### Dependencies

The pinned manifest includes NumPy 1.26.4, pandas 2.2.1, SciPy 1.12.0, scikit-learn 1.4.1.post1, statsmodels 0.14.1, Matplotlib 3.8.3, Seaborn 0.13.2, PyYAML 6.0.1, pytest 8.1.1, and Jupyter packages; see `requirements.txt` and `environment.yml` for full pins. The inspected research analysis imports SciPy/statsmodels but no model framework. `scikit-learn` appears in the environment and benchmark metadata allowlist; no active research-model use was found. Do not add a modeling dependency until the real task and target are known.

## 5. Synthetic-data dependency inventory

| Dependency | Evidence | Classification | Migration implication |
|---|---|---|---|
| Default research input is `data/synthetic/main_dataset.csv`, and `input.synthetic: true` | `configs/study.yaml`; `src/load_dataset.py:250-251`; `README.md` synthetic notice | **REPLACE** as primary evidence; **KEEP** as explicitly isolated fixture | Add a real-data config/profile and keep outputs/provenance separate. Current file is ignored/untracked. |
| `_SIMULATED` suffix removal | `configs/study.yaml: input.strip_suffix`; `strip_column_suffixes` in `src/load_dataset.py` | **ADAPT** | Use an explicit schema mapping/alias layer; never silently rename arbitrary production fields. |
| Predefined synthetic columns and marker combinations | `configs/study.yaml` `columns` / `markers` | **ADAPT** | Validate against real data dictionary and frozen codebook; do not infer a construct from similarly named fields. |
| Derived stored rates are ignored and recalculated from counts/word counts | `compute_derived_metrics` in `src/load_dataset.py` | **KEEP conditionally** | Retain only if real data supply valid raw counts and a matching denominator. If only text exists, a validated coding/word-count stage is required first. |
| One row treated as one author in current synthetic data | `configs/study.yaml` says author-level assumption; README limitation says no `author_id`; `metrics.author_level` supports pooling multiple posts only if real `author_id` exists | **REPLACE** assumption | Establish post/user schema and group by stable pseudonymous author ID; use author as inferential unit if RQs concern people. If IDs unavailable, change estimand and address pseudoreplication. |
| Fixed quality filters: 100–3000 words, 1–21 sessions/week, exclude unknown student evidence | `configs/study.yaml`; `apply_quality_filters` | **ADAPT** | Rejustify thresholds from protocol/domain, preserve records and exclusion reasons, decide missing/unknown handling before outcome inspection. Do not transfer synthetic outlier thresholds blindly. |
| Three duration bins and `<1 month` vs `>3 months` contrast | `configs/study.yaml`; `docs/preregistration.md` | **ADAPT** | Confirm duration is available and measured comparably. Pre-register changes; inspect sample sizes before fixing bins. |
| Synthetic marker counts and statistically significant generated contrasts | Local synthetic dataset and `src/bench_rq2.py`'s known `GROUP_RATE` | **REMOVE** as scientific evidence | Synthetic effects are only pipeline fixtures. Do not use generated p-values/effect sizes in real-world claims. |
| Seeded synthetic generation in `bench_rq2.py` and generic benchmark harness | `src/bench_rq2.py`, `src/benchmark.py` | **KEEP** only as test/engineering tooling | Keep separate from real-data research pipeline and label artifacts by their provenance. |
| Research result artifacts prefixed/watermarked `synthetic_*` | `src/stats.py`, `results/tables/`, `results/figures/`, current article | **ADAPT** | Generate new artifacts in a distinct run directory with source hash, config hash and data provenance; preserve old outputs. |
| Benchmark JSONL contains synthetic code workloads and environment details | `data/raw/test_run.jsonl`, `README.md` | **KEEP** for engineering comparison; **REMOVE** from behavioral research analysis | Maintain separate IDs, folders and report sections. |
| Current preprocessed research file and paper statistics | `data/interim/analysis_set.csv`, `results/tables/synthetic_*`, `reports/ieee/sections/03_results.tex` | **REMOVE/REGENERATE** for empirical claims after real data arrives | Archive existing synthetic artifacts; never overwrite them or silently relabel them as real. |

### What can and cannot be concluded about synthetic generation

- `data/synthetic/main_dataset.csv` is visibly synthetic: IDs `SYN0001`–`SYN0360`, `_SIMULATED` field suffixes, and README documentation state it is generated. It has 360 rows, 22 fields, 360 unique record IDs, no blank cells in the inspected CSV, and no exact duplicate rows.
- The research dataset generator is **not present** in the repository and the CSV is ignored by Git. The precise distributions, code that generated its outcomes, and whether/how its features were coupled therefore cannot be independently audited from this checkout. The configured filters and assumptions are documented, but they are not evidence that those choices represent actual users.
- The separate benchmark adapter generator *is* present in `src/bench_rq2.py`: 400 simulated authors by default; heavy-tailed posts per author via Pareto(shape 1.2); lognormal word lengths (median parameter 150, sigma 0.7); Poisson marker counts with group rates 4/6/8 per 1,000; and approximately 3% injected missing/zero edge cases. Since marker rates are generated from duration groups, benchmark RQ2 separation is built into the generator and is not a valid estimate of a human relationship.
- The generic benchmark's `make_input` generates 20,000 seeded random values, then times sorting. It tests harness behavior, not the research model.

## 6. Available dataset profile

### Real-world dataset availability

No real-world research dataset could be identified in the repository. In particular:

- `data/coded/` and `data/ids/` contain only `.gitkeep`.
- `data/raw/` contains `.gitkeep` and a benchmark JSONL log. Other ignored JSONL files are benchmark runs, not text corpora.
- `data/interim/` contains outputs derived from the synthetic test dataset or benchmark runs.
- `data/processed/measurements*.csv` are performance/load-test measurements.
- No raw post-text corpus, real coded author/post table, source manifest, DOI, or dataset card was found.

**Dataset name, source, provenance, and license:** unavailable. `LICENSE-DATA` grants CC BY 4.0 to codebook, coded data and results stored in this repository; it does not establish redistribution rights or license for a future external source. `docs/data_management.md` describes intended public-post data handling, but public accessibility alone does not settle platform terms, copyright, privacy, ethics, or redistribution rights.

### Descriptive profile of the local synthetic research file

These numbers describe only the available **synthetic fixture**, not a real population. Counts below were computed directly from the current local `data/synthetic/main_dataset.csv` by reading the CSV; no repository artifact was changed.

| Property | Observed fixture value |
|---|---|
| Shape | 360 rows × 22 columns |
| Unit represented | Synthetic record; README/config assume one row per author, but no `author_id` exists |
| Platforms | Replika 188; Character.AI 172 |
| `student_evidence` | explicit 258; probable 46; unknown 56 |
| Duration groups | `<1 month` 90; `1-3 months` 120; `>3 months` 150 |
| Main motives | emotional_support 90; stress_relief 86; roleplay 58; curiosity 43; boredom 42; loneliness 41 |
| Human contact change | unchanged 207; decreased 66; increased 51; unknown 36 |
| Missing cells / exact duplicate rows | none observed in this fixture |
| Source labels/ground truth | no independently validated labels; marker counts and metadata are synthetic fields |
| Raw text / coder record | absent |

| Numeric field | Min | Median | Max | Mean |
|---|---:|---:|---:|---:|
| `duration_months_SIMULATED` | 0.07 | 2.45 | 60 | 4.519 |
| `sessions_per_week_SIMULATED` | 0 | 3 | 70 | 3.836 |
| `word_count_SIMULATED` | 35 | 112 | 4,500 | 155.936 |
| `attachment_count_SIMULATED` | 0 | 1 | 38 | 1.503 |
| `fear_of_loss_count_SIMULATED` | 0 | 0 | 24 | 0.428 |
| `daily_support_count_SIMULATED` | 0 | 1 | 4 | 0.897 |
| `social_avoidance_count_SIMULATED` | 0 | 0 | 32 | 0.575 |

The synthetic fixture's duration strata are not extremely imbalanced, but their balance has no bearing on a future real sample. The current fields contain no identifiable temporal sequence or author grouping, so temporal/user-level dependence cannot be estimated. Lack of missing cells in this generated file cannot establish that real data will be complete. The dataset is unsuitable as evidence for prevalence, association, or causation in human users; it is suitable only for exercising software paths.

### Dataset-specific blockers

Before statistical migration decisions, supply:

1. The actual dataset (or a securely accessible location plus a non-sensitive schema sample), its exact version/hash, and stable citation/source.
2. License/terms, collection dates/method, sampling frame, inclusion/exclusion criteria and any source platform/API constraints.
3. Data dictionary with field meanings, types, units, allowed values, missing-value conventions and known transformations.
4. Unit of observation, author/post IDs, duplicate semantics, repeated-measure/temporal structure, and whether data are already aggregated.
5. Whether original text is available, how markers were assigned, who coded them, codebook version, and reliability results.
6. Ethics/IRB or institutional determination, consent/public-data rationale, de-identification process, deletion/withdrawal policy and data-retention constraints.
7. The intended primary analysis population and estimand; confirm whether the preregistered RQs remain the target.

## 7. Synthetic versus real-data compatibility

The “real-world data” column is intentionally marked unknown because no such data are present.

| Component | Synthetic data | Real-world data | Compatibility | Required changes |
|---|---|---|---|---|
| Input representation | CSV with `record_id`, platform, metadata and marker counts; simulated suffixes | Unknown | Unknown | Obtain data dictionary; explicit schema mapping and versioned validation. |
| Feature availability | Duration, sessions, word counts, marker counts, student evidence, platform and synthetic derived rates | Unknown | Unknown | Map only semantically equivalent fields; do not manufacture unavailable measures. |
| Feature meaning / units | Config-defined; some explicitly marked assumptions | Unknown | Unknown | Confirm operational definitions against source/coding protocol; document units and scope. |
| Target variables | RQ2/RQ3 outcomes are arithmetic marker rates, with generated counts | Unknown; no verified ground truth present | Not supervised learning as currently designed | Confirm if coded counts are valid measures; coder reliability required. No target prediction claim is supported. |
| Data distributions | Hand-created; generator for 360-row fixture unavailable; benchmark generator is known and encodes group effects | Unknown | Not comparable | Compute descriptive profiles only after real data access; do not transfer synthetic filters or expected effects. |
| Data quality | Fixture has no blank cells; explicit synthetic edge cases and known configured outliers | Unknown | Unknown | Profile missingness, duplicates, invalid values, coder ambiguity, source deletion and outliers. |
| Sample dependencies | Config assumes one row per author; synthetic rows lack author IDs | Unknown | Unknown | Determine author/post nesting and temporal structure; use group-aware aggregation/inference/splits as applicable. |
| Noise | Marker counts artificially generated | Unknown; coding and measurement error unquantified | Unknown | Validate codebook and coder agreement; adjudicate disagreements. |
| Missing values | No blanks in research fixture; benchmark fixtures inject some by design | Unknown | Unknown | Define field-specific missingness handling; report missingness and sensitivity. |
| Class/group balance | Synthetic duration counts 90/120/150 | Unknown | Unknown | Report real counts; assess whether planned contrast has adequate support. |
| Ground-truth availability | Simulated marker values, not external ground truth | Unknown | Insufficient for claims | Identify label provenance and reliability; do not equate computed marker counts with clinical or behavioral truth. |
| Evaluation methodology | Synthetic inferential statistics plus separate synthetic software benchmarks | Unknown | Research evaluation cannot transfer | Separate software tests from empirical analysis; choose methods from real unit of analysis and estimand. |
| Compute requirements | Current files are small; pipeline uses standard CPU pandas/scipy stack | Unknown | Likely code path can scale, but unverified | Measure source size and memory after dataset delivery; no evidence for GPU/model needs. |

## 8. Algorithm/model suitability

### What the repository actually implements

The behavioral research path is a **content-analysis/statistical pipeline**, not a trained predictive model. It recomputes marker frequencies per 1,000 words, compares duration groups with non-parametric tests, estimates rank correlations and fits a small OLS model. It has no training loop, learned parameter checkpoint, objective function, validation/test split, or supervised prediction evaluation. The output construct depends on how marker categories are coded, not on a fitted ML model.

The separately named “proposed” algorithm in Task 3 is a pandas groupby implementation of author-level aggregation, compared against a row-wise implementation. It is an engineering implementation comparison, not the psychological research method.

### Recommendation

**Recommended option: 2, data pipeline and study-operationalization adaptation; no major algorithm redesign is justified yet.**

Retain the mathematical rate formulas and non-parametric/statistical tools if the real dataset has the required measures and author-level structure. Adapt ingestion, ID handling, schema validation, missingness/outlier logic, marker measurement documentation, aggregation and analysis outputs. Revisit each inferential method when the actual fields, group sizes, sample dependencies and measurement reliability are known. Do not introduce a predictive ML model: there is no verified supervised target or research question asking for prediction.

If the real dataset is raw text rather than coded data, a validated coding stage is a new prerequisite; automatic classifier/model development would be a separate research decision, not an automatic consequence of changing the source. If the dataset lacks duration or suitable markers, the current RQs may require redesign.

### Risks in current assumptions

- The loader checks required fields and basic non-negativity but does not establish construct validity, allowed category values, unique records, realistic denominators, missingness mechanisms, or coder reliability.
- `apply_quality_filters` applies fixed word/session bounds and excludes unknown student evidence. These are declared assumptions based on simulated records; they require a real-data rationale and sensitivity analysis.
- `stats.py` uses group tests/correlation and OLS on rows. Whether rows are independent is unresolved until actual author/post identifiers are known.
- If multiple posts per user are present, treating posts as independent would inflate effective sample size. `metrics.author_level` already demonstrates pooling by author ID for one marker field, but the active `load_dataset` workflow currently does not establish that grouping.
- A very small p-value on synthetic data can result from generated relationships. It is not evidence of robustness or external validity.
- `scikit-learn` is pinned but no active prediction model was found; its presence alone is not grounds to add model-related claims.

## 9. Research methodology assessment

`docs/preregistration.md` specifies:

- RQ2: whether marker frequency differs between `<1 month` and `>3 months`, directional one-sided Mann–Whitney U; Cliff's delta with bootstrap CI; secondary Jonckheere–Terpstra trend.
- RQ3: positive Spearman relationship between usage duration/intensity and isolation-avoidance index.
- Unit: author, with posts/words pooled per author.
- Inclusion: English posts, explicit use duration, at least 100 words per post.
- Reliability: second coder on random 10–20% and Cohen's kappa target ≥0.6, with codebook revision if below target.

These are potentially measurable only if the real dataset contains a defensible author-level unit, duration, valid marker data, language and enough observations in the relevant groups. The actual corpus may not support them; no compatibility conclusion can be made until the dataset is examined. The registration date remains `TODO`, and current `study.yaml` contains additional assumptions about student evidence, marker composition, session bounds and outliers. Any changes after examining authentic outcomes should be transparently labeled exploratory or preregistered amendments.

| Validity type | Current status / risk | Required evidence or control |
|---|---|---|
| Construct | Marker counts are configured but codebook-to-construct validity and coder performance are not demonstrated here. | Frozen operational definitions; coder training; reliability and adjudication; state what marker rates do and do not represent. |
| Internal | Cross-sectional observational relationships cannot establish causality; selection/confounding likely. | Avoid causal language; specify covariates only with substantive justification; conduct sensitivity analysis. |
| External | Synthetic data provide no external validity; future corpus may be platform- and self-selection-biased. | Sampling description, platform coverage, period and population limits. |
| Statistical conclusion | Independence, sample size, missingness, group support and model assumptions unknown. | Examine real data; select author/group-aware inference; justify one-sided testing and multiplicity; report effect sizes/intervals. |
| Reproducibility | Real dataset and registration date are absent; the current primary synthetic file is ignored/untracked. | Versioned data provenance, locked config/codebook, hashes, environment, immutable run outputs, and documented access constraints. |
| Ethics/privacy | Public-post intention documented, but actual source, permission/terms, ethics determination and disclosure risk unresolved. | Institutional determination, minimization/de-identification, privacy review, restricted raw storage and publication review. |

Current claims that cannot be supported as empirical human findings: all reported synthetic RQ2/RQ3 p-values, effect sizes, coefficients, group medians, frequency distributions and statements about students or AI-companion users. The Task 3 speed comparison can support only a narrow observation about two implementations on its synthetic 1,848-row workload and recorded host; it does not support behavior or general-purpose performance claims.

## 10. Proposed evaluation protocol

The protocol is conditional on receiving the actual dataset. This study currently has no predictive model, so train/validation/test splitting and hyperparameter search are **not applicable** unless scope changes to prediction.

1. **Freeze source and provenance.** Record dataset title/version/hash, source/citation, license/terms, collection dates, inclusion protocol, institutional ethics determination, and a data access statement. Keep raw text outside public Git where required.
2. **Define a data contract.** Specify one row per post or one row per author, IDs, language, duration, session variable, word count, marker counts, coder/source fields, allowed values, missing-value representation and derived fields. Validate uniqueness and relationships rather than just column presence.
3. **Create an immutable intake/profile stage.** Preserve the original file; produce a separate validation report with row/column counts, types, missingness, duplicate IDs/text hashes, invalid values, group counts, ranges, distributions and privacy-safe summaries. Do not mutate the source in place.
4. **Audit linkage and dependence.** Determine multiple posts per author, repeated/temporal sampling and platform clustering. Pool marker/word totals at author level for the preregistered unit where post data support it. If author linkage is unavailable, revisit estimand/inference rather than assume independence.
5. **Validate measurements.** Freeze the codebook before primary coding; use the preregistered 10–20% independent double-coded sample; report an agreement statistic appropriate to marker type and prevalence (Cohen's kappa only if assumptions fit), confidence interval, adjudication process and sensitivity to alternate coding.
6. **Revise eligibility filters before outcome testing.** Keep explicit reason-coded exclusions. Justify any word-length/duration/session thresholds from the protocol or measurement validity; report a flow diagram and compare included/excluded profiles. Treat unknown student evidence transparently, not as an automatic deletion unless the sampling definition requires it.
7. **Primary RQ2.** If the duration bins and outcome are available, retain the preregistered author-level `<1` vs `>3` contrast and appropriate one-sided Mann–Whitney U with effect size and interval; inspect ties/distribution and group sizes. Report the three-group trend as secondary. Clarify whether bootstrap resampling is by author (not post) and whether p-values require multiplicity adjustment.
8. **Primary RQ3.** Use Spearman for monotone association only if duration and marker index are meaningful and observations independent at the selected unit. If repeated posts/authors or clusters remain, aggregate at author level or use a justified clustered model. Use OLS as adjusted sensitivity analysis only after checking residual form, heteroskedasticity, collinearity and influential observations; report robust uncertainty if appropriate.
9. **Uncertainty and robustness.** Report effect estimates with 95% intervals, group denominators and missingness. Bootstrap at the independent sampling unit; use sensitivity analyses for coding disagreement, duration operationalization, exclusions, missing data and influential cases. Set random seeds and record software/config/data hashes.
10. **No ML split unless predicting.** If a new prediction objective is approved, define a leakage-safe group split by author and/or temporal holdout before modeling; fit imputation, scaling and feature selection only on training data; keep final test data untouched during model choice; compare to simple domain-relevant baselines. Do not use random row splits when authors or posts overlap.
11. **Engineering measurements stay separate.** Retain the Task 3 benchmark only for implementation performance. Use repeated independent runs or processes if making broad performance claims; account for order/autocorrelation and host variance. Do not use research-post metrics as performance targets.
12. **Error analysis and reporting.** Inspect coding disagreements and unexpected/extreme records using privacy-safe identifiers; publish a data availability statement, codebook, analysis config, results tables/figures and limitations without revealing identifying text.

## 11. Target architecture

### Proposed data flow

```mermaid
flowchart LR
  A[Documented real corpus<br/>source + license + ethics basis] --> B[Immutable restricted raw store]
  B --> C[Intake manifest + hash + schema validation]
  C --> D[Privacy minimization / pseudonymous IDs]
  D --> E{Already coded?}
  E -->|Yes| F[Validate codebook, coder and data quality]
  E -->|No| G[Manual coding workflow + double-code sample]
  G --> F
  F --> H[Author/post linkage + eligibility report]
  H --> I[Analysis-ready derived table]
  I --> J[RQ2/RQ3 statistics with unit-aware uncertainty]
  J --> K[Versioned tables, figures and run manifest]
  K --> L[IEEE paper results and limitations]
  T[Synthetic fixtures] -. tests only .-> C
  U[Task 3 engineering benchmark] --> V[Separate benchmark outputs]
```

### Module responsibilities

- **Source adapter:** reads the documented source format; validates schema version and encodings; never changes the original file.
- **Provenance/ethics manifest:** dataset citation, license/terms, collection/version/date, hash, access restrictions, ethics basis and processing run ID.
- **Privacy boundary:** local/restricted raw text, pseudonymous author/post IDs, minimum necessary fields, no accidental raw-text export.
- **Coding layer:** frozen codebook, independent coding and adjudication if labels are not supplied by a validated source.
- **Quality/validation layer:** field-level constraints, duplicate/linkage checks, missingness/exclusion log, distribution and sample-flow report.
- **Analysis table builder:** author-level pooling or another explicitly justified unit; computes derived rates only from validated numerator/denominator fields.
- **Statistical analysis:** preregistered RQ analyses plus diagnostics/robustness; does not train a predictive model unless separately approved.
- **Reporting/artifacts:** output directory unique to the dataset/config/code version; figures and tables point to the same run manifest.
- **Synthetic fixture adapter:** remains available for unit and contract tests and is physically/logically prevented from being labeled empirical.
- **Engineering benchmark path:** remains separate; no shared result files with behavioral inference.

### Current-to-target component disposition

| Current component/path | Proposed action |
|---|---|
| `src/load_dataset.py` | Retain core validation/derived-metric concepts; refactor its input schema, suffix handling, unit/ID validation, missingness and quality report for actual data. |
| `configs/study.yaml` | Create or revise a real-data profile only after data dictionary/protocol review; keep existing synthetic config frozen for reproducibility. |
| `src/stats.py` | Retain candidate statistical functions; revise group/unit handling and output names after methodological review; add diagnostic reporting where justified. |
| `src/metrics.py` | Retain and extend pooling only if actual coded post rows carry stable pseudonymous author IDs; otherwise adapt to source unit. |
| `src/bench_rq2.py`, `src/benchmark.py`, `src/benchmark_comparison.py` | Keep isolated as synthetic software/performance fixtures. Do not route empirical corpus into them unless specifically timing code and label that as an engineering experiment. |
| `src/process_data.py`, `src/load_test.py`, `src/visualize.py` | Keep for their existing benchmark/load-test use. Not part of research corpus ingestion. |
| `src/make_paper_artifacts.py`, `reports/ieee/` | Regenerate a new, provenance-linked set of research artifacts after real analysis. Preserve existing synthetic paper outputs and label them as pipeline validation. |
| `scripts/run_all.sh` | Separate unit/fixture checks, real research analysis and engineering benchmarks; require explicit input/profile/output directory for real runs. |
| `tests/` | Retain synthetic unit fixtures; add tests based on an approved synthetic fixture that mirrors the real schema, without committing restricted data. |
| `notebooks/01_data_analysis.ipynb` | Keep as Task 3 notebook; create a separate research-analysis notebook only if it adds reproducible value beyond the script pipeline. |
| `data/coded/`, `data/ids/`, `docs/data_management.md` | Populate only in accordance with access/ethics rules; document lifecycle and whether contents are intentionally excluded from Git. |
| `requirements.txt`, `environment.yml`, `Dockerfile` | Retain pinned baseline; add dependencies only when a justified data format or approved modeling objective requires them. |

No architecture change requires committing raw or identifiable data. The source can remain external/restricted while reproducible derivatives and a non-sensitive manifest are used, subject to license and ethics conditions.

## 12. File-by-file migration roadmap

Stages are ordered by dependency. No implementation is performed in this audit.

| Priority / stage | Files likely affected | Changes and dependencies | Expected outputs and acceptance criteria | Validation / risks |
|---|---|---|---|---|
| **P0 — Dataset and governance decision** | New dataset card/source manifest; `docs/data_management.md`; possibly `LICENSE-DATA` | Obtain exact corpus, source/version, license, ethics/privacy basis, data dictionary, unit/IDs and coding provenance. Depends on data owner/institution. | Signed-off dataset profile and access statement; explicit go/no-go for analysis. | Independent legal/ethics review as needed. Blocker: no corpus currently present. |
| **P1 — Schema and data contract** | `configs/study.yaml`; `src/load_dataset.py`; new `src/schema.py` or equivalent only if needed | Define real input mapping and validation, ID uniqueness/linkage, allowed values, missingness, source hash, output isolation. Retain synthetic profile unchanged. | Validated intake report and deterministic derived table from a frozen fixture. No silent field coercion. | Schema tests, malformed/missing/duplicate fixtures; privacy review. |
| **P2 — Codebook and measurement validation** | `codebook/*`; `docs/preregistration.md`; optionally new coding guide/tool | Align markers with actual data; freeze coding version; double-code 10–20% if raw text/manual coding; calculate suitable reliability and adjudicate. | Versioned codebook, coder agreement report, decision log. | Reliability statistic matches label scale/prevalence; no text in public outputs. |
| **P3 — Unit and preprocessing adaptation** | `src/load_dataset.py`; `src/metrics.py`; `configs/study.yaml`; `tests/test_pipeline.py`, `tests/test_metrics.py` | Handle post/user table; aggregate markers and words by author or justified unit; revise filters after protocol review; retain exclusion reasons and sample-flow counts. | Analysis-ready table with one row per chosen analysis unit; input-to-output reconciliation. | Invariants: no duplicate author aggregates, counts reconcile, no leakage across entities; sensitivity to exclusions. |
| **P4 — Methodology lock** | `docs/preregistration.md`; `configs/study.yaml`; `src/stats.py` | Confirm/modify RQs, hypotheses, one/two-sided tests, duration bins, covariates, multiplicity and unit-aware CIs before outcome analysis. | Dated protocol/amendment and config hash. | Review by research team; avoid outcome-driven protocol changes. |
| **P5 — Analysis and diagnostics** | `src/stats.py`; possibly `src/make_paper_artifacts.py`; tests | Generate empirical RQ outputs with appropriate sampling unit, diagnostics, uncertainty, robustness and error analysis. | Tables/figures, descriptive and exclusion reports, machine-readable run manifest. | Independent recomputation; check assumptions and provenance. |
| **P6 — Output/report separation** | `scripts/run_all.sh`; `reports/ieee/`; `README.md`; new research notebook only if useful | Separate synthetic fixture and real analysis outputs; ensure all reported numbers derive from one frozen real-data run; remove unsupported claims, preserve synthetic benchmark section separately. | Draft paper with source citation, real data methods/results, limitations and data statement. | Cross-check every table/figure to run ID and hashes; no synthetic numbers presented as real. |
| **P7 — Reproducibility and release review** | `requirements.txt`, `environment.yml`, `Dockerfile`, CI/tests, data docs | Lock environment; test from clean checkout using permitted data access; publish code and allowed artifacts. | Reproducible build/run record and test report; data access instructions. | Clean-room rerun; license/security/privacy check; no raw restricted data in Git. |

### Mandatory versus optional

**Mandatory:** obtain/provenance the real dataset; verify license/ethics/privacy; establish unit and field semantics; validate marker/coder quality; adapt schema/filters; separate real and synthetic outputs; update protocol and results; verify reproducibility and data lineage.

**Optional, only if justified by dataset/objective:** predictive modeling, NLP classifiers, GPU dependencies, imputation models, nested cross-validation, temporal forecasting, dashboards, or a new microservice. None is supported by the repository's current research objective alone.

## 13. IEEE paper impact and required artifacts

| Paper section | Required migration treatment |
|---|---|
| Introduction / Research Gap | Keep literature framing only after verifying it still matches the actual population/platform and the dataset's scope. Narrow claims to what the corpus can answer. |
| Research Questions | Retain RQ2/RQ3 only if duration, marker outcomes, and an appropriate independent unit are available. Otherwise document a protocol amendment before primary testing. |
| Contributions | Replace “synthetic pipeline validation” contribution with actual dataset/coding/method contribution only after execution; do not claim human evidence from simulation. |
| Mathematical Formulation | Preserve rate formulas only if counts/denominators are defined and valid; add author-level aggregation and missingness definitions; remove unsupported assumptions. |
| Methodology | State source/version, sampling, inclusion, ethics/privacy, unit, codebook, coder training/reliability, preprocessing, missingness, exclusions, and statistical plan. |
| System Architecture | Show data custody/privacy boundary, source adapter, quality/coding, author aggregation, statistical pipeline, and provenance-linked outputs. |
| Experimental Setup | Report real sample counts, dates, platform/source mix, environment and software/config hashes; avoid conflating study analysis with Task 3 microbenchmark/load test. |
| Results and Discussion | Rebuild tables, tests, effect sizes, intervals and plots from a single immutable real-data run; distinguish descriptive associations from causal effects. |
| Limitations / Threats to Validity | Address source/platform selection, deletion/survivorship, self-selection, coding validity, missingness, clustered observations, confounding, privacy and generalizability. |
| Conclusion | Remove synthetic p-values/effects as evidence about people. State only conclusions supported by the real corpus and preserve uncertainty. |

Required implementation artifacts include: dataset/provenance manifest; schema and quality report; sample-flow/exclusion table; descriptive table; coder agreement table if applicable; RQ2 and RQ3 result tables with effect estimates and intervals; distribution/association plots; robustness/sensitivity report; analysis config/data/code hashes; and a run manifest linking all paper outputs to one run. Preserve existing synthetic outputs as clearly labeled pipeline-test artifacts.

## 14. Risks and unresolved questions

1. **Blocking: dataset is not located.** No real corpus or verified access path exists in the repository snapshot.
2. **Provenance/licensing unknown.** Public visibility does not establish reuse, redistribution or ethical approval.
3. **Measurement unknown.** There is no real coding table or evidence of coding quality; current marker definitions include explicit assumptions.
4. **Unit unknown.** The preregistered author-level unit conflicts with the synthetic one-row/no-author-ID limitation. Real entity linkage is decisive for valid uncertainty.
5. **RQs may not fit.** Required variables and group sizes are unknown. A changed RQ must be documented, not silently substituted.
6. **Synthetic generator gap.** The 360-row generator is missing and its input is ignored by Git, weakening reproduction of current pipeline examples.
7. **Threshold transfer risk.** Synthetic outlier and eligibility bounds should not automatically filter real observations.
8. **Claim contamination.** Current IEEE and README contain synthetic findings; future article artifacts must be regenerated and provenance checked, while preserving the old version.
9. **Potential privacy disclosure.** IDs, quotations, dates, or rare attributes may re-identify public-post authors; derived data need a disclosure review.
10. **Environment mismatch.** Pinned target environment differs from runtimes in historical benchmark logs. This is relevant to engineering benchmark reproducibility, but does not block data migration itself.

### Minimal clarifications needed to proceed

1. Where is the real dataset (repository path or secure access location), and what is its citation/version and license?
2. Is it raw text, post-level coded data, or author-level aggregates? Please provide its data dictionary and tell us whether stable pseudonymous author IDs are included.
3. What ethics/consent or public-data determination and redistribution/storage restrictions apply?
4. Should the preregistered RQ2/RQ3 remain primary, or is the real dataset intended to motivate different research questions?

## 15. Implementation acceptance criteria

Implementation should not start until P0 is resolved. A migrated project is acceptable when all applicable criteria below are met:

- The real dataset has a stable provenance citation/version/hash and a documented license/terms and ethics/privacy basis.
- The real-data schema is explicit and versioned; required fields, types, ranges, IDs, duplicates and missing-value semantics are validated.
- Raw input is immutable and never overwritten; restricted data are not committed or copied into unrestricted outputs.
- The unit of observation and inferential unit are documented; repeated author/post records are aggregated or modeled appropriately.
- Marker definitions trace to a versioned codebook/source; coder agreement and adjudication are reported where manual coding is used.
- Eligibility/exclusion choices are justified before primary outcome analysis, logged by reason, and reported with sample-flow counts.
- Synthetic fixtures remain clearly isolated to tests and are not consumed as empirical input by default.
- Every empirical table/figure is generated from a single identified real-data run and accompanied by dataset/config/code/environment provenance.
- RQ2/RQ3 methods are retained or formally amended based on field availability, group support, independence, diagnostics and the preregistration record.
- CIs and tests resample/operate at the independent unit; missingness, multiplicity, assumptions and robustness are reported as appropriate.
- Existing automated tests are extended for the new contract; a clean reproducibility run succeeds using only authorized data access.
- Paper, README, plots, tables and conclusions contain no stale synthetic numerical findings represented as real-world evidence.
- Engineering benchmark outputs remain separate from behavioral research results.

## 16. Recommended sequence

1. **Stop before implementation** and provide the dataset or secure path, data dictionary, source/license, unit/ID details, and ethics/privacy determination.
2. Profile the authentic dataset without modifying it; issue a data-quality and compatibility addendum to this audit.
3. Decide whether the original RQs and author-level estimand are still measurable; document protocol amendments before testing outcomes.
4. Freeze schema, codebook and filtering rules; implement a separate real-data profile and preserve the synthetic profile as a test fixture.
5. Implement and validate preprocessing, author linkage and coder reliability as applicable.
6. Run primary analyses plus diagnostics/robustness into a new provenance-specific output directory.
7. Regenerate paper artifacts from that run; review every claim and privacy risk.
8. Perform clean-environment reproducibility and release checks; preserve all previous synthetic and engineering artifacts.

**Final recommendation:** the repository is not ready for real-world dataset migration implementation because the real dataset is not present or identified. Preserve the existing statistics and benchmark utilities as candidate components, but do not change the configured analysis or make empirical claims until the dataset, provenance, ethics basis, schema, unit of analysis, and coding quality have been established.
