# Stage 3.1 — Real Dataset Compatibility and Pipeline Validation

**Research title:** Anticipated Mourning of AI Companion Loss: A Bootstrap-Based Secondary Analysis  
**Branch:** `feat/ai-loss-empirical-analysis`  
**Protocol:** `ai-loss-e2-protocol-v1.2` (draft at this Stage 3.1 snapshot; later frozen by researcher in [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md))  
**Schema adapter:** `ai-loss-e2-v1.3`  
**Empirical analysis:** Not run. The CSV was inspected for metadata and headers only.

## A. Schema repair

The earlier strict schema contained 23 fields and did not match the supplied file. The missing fields were `participant_key`, `study_population_eligible`, and `ai_companion_eligible`. Stage 3.1 retains that schema as `verified_original_eligibility` for a future custodian-reviewed release and adds `observable_screening` for the current source.

The observable profile requires 20 source columns: six screening fields (`Finished`, `att_1`, `att_2`, `Q_RecaptchaScore`, `Q_RelevantIDDuplicate`, `comp_1`) and fourteen mourning items across the seven conditions. The three custodian-only fields are optional only in the sense that they are not required by this profile; they are not loaded or synthesized. Other CSV fields are excluded by `read_csv(usecols=...)`.

The observable profile creates `__source_record_index` deterministically from source row order. It is used only in memory to preserve pairing across the seven conditions. It is not derived from an identifier, is rejected by result-bundle export safeguards, and does not establish that source rows represent unique participants. The audit explicitly records participant uniqueness as unverified.

The observable cohort applies the documented filters: `Finished == 1`, both attention checks equal 2, reCAPTCHA score greater than 0.5, duplicate flag not true, and `comp_1 == 1`. Missing and unknown predicate values fail that rule; an unknown duplicate flag is excluded. The adapter does not load app-name text to reconstruct AI-companion eligibility. It does not infer residence or consent. The source has no verified residence field, and the meaning of its consent field is unresolved.

Schema compatibility is reported separately from authorization. The actual file is compatible with `observable_screening` and incompatible with `verified_original_eligibility`. Neither fact authorizes use. The observable cohort cannot be described as the original preregistered eligible sample; generalizability and AI-companion eligibility remain unresolved.

## B. Dataset compatibility and privacy

Metadata-only inspection of `data/external/data.csv` returned:

- 463 CSV records and 81 columns.
- SHA-256 `41D5848A1D27F3B22F02015A21EEC14EC09FDCFE8B0002CD3E60B0C046297DBF`.
- Zero duplicate headers; valid UTF-8.
- 20 of 20 observable-schema fields present; zero missing.
- Strict verified-release schema: incompatible (the key and two eligibility fields are absent).
- 61 source columns excluded before analytical loading.

`--mode inspect` counts CSV records and validates headers/checksum without loading respondent values into a DataFrame. The actual dataset was not passed to prepare/analyze/sensitivity. Git ignores the CSV and `git ls-files` confirms it is untracked. `.dockerignore` excludes `data/external/` from image build context. `.venv/` and generated `results/ai_loss_e2/` are ignored. Existing historical evidence was preserved.

## C. Implementation changes

Stage 3.1 changed:

- `src/datasets/ai_loss/e2.py` — two schemas, metadata inspection, profile-specific screening, selective loading, internal source-row linkage, separate unresolved eligibility status.
- `src/datasets/provenance.py` — schema version updated to v1.3; real-data authorization remains fail-closed.
- `src/analysis/repeated_measures.py` — internal row linkage works for the observable schema without calling source rows participants.
- `src/ai_loss_e2_cli.py` — schema-only inspection reports both profiles; synthetic validation exercises the observable schema end to end and writes test artifacts.
- `src/reporting/result_bundle.py` — aggregate artifact exports and checksums; source-row linkage is forbidden in bundles.
- `src/reporting/research_figures.py` — aggregate condition, paired-contrast forest, and bootstrap robustness plots with explicit synthetic labels during validation.
- `configs/profiles/ai_loss_e2.yaml` and `data/external/ai_loss_e2_manifest.template.json` — separate profile rules and schema version.
- `tests/test_ai_loss_e2.py` — regression coverage for observable schema, conservative screening, selective loading, linkage, full synthetic analysis, artifacts, and figures.

Existing Stage 2–3 files remain part of the working tree, including `src/analysis/empirical_sensitivity.py`, README/CLI integration, profile and manifest gates, tests, and protocol/pipeline documentation. The existing final paper and historical research results were not changed.

## D. Execution environment and automated tests

Python and pytest ran only inside the existing `ai-companion-markers` Docker image.

- Docker Desktop 4.95.0; Engine 29.8.2; context `desktop-linux`.
- Image ID `sha256:a313c9c4769e2b894ab8fded6621a62b3ae9fafe283869add800286ce237bb3b`.
- Container: Python 3.11.9, Linux x86_64, WSL 2 kernel `6.6.87.2-microsoft-standard-WSL2`.
- 8 visible CPUs (Intel Core i5-9300H); no container CPU or memory cgroup limit detected; visible memory 8,242,028,544 bytes.
- Installed versions: NumPy 1.26.4, pandas 2.2.1, SciPy 1.12.0, statsmodels 0.14.1, PyYAML 6.0.1.

Command:

```powershell
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m pytest -q -rs
```

Final result: **97 collected, 97 passed, 0 failed, 0 skipped, 0 warnings**. The final run completed in 28.67 seconds. The initial run found three test-code failures: two NameErrors and one assertion that still expected the superseded strict schema. The NameErrors were fixed, and the schema assertion now verifies the intended observable-profile fallback. No dependency changes were required.

The source now has 68 top-level `def test_` functions (52 at the starting commit, 11 from Stage 2–3, and five added in Stage 3.1). Pytest's 97 collected cases also include class-based tests and parameterized cases.

## E. Synthetic end-to-end validation

The CLI synthetic-validation run used 24 fabricated records with exactly the 20 observable source fields. It successfully performed screening, two-item composites, seven condition summaries, six paired contrasts, participant-level bootstrap intervals, paired t-tests, Cohen's `dz`, Holm adjustment, Wilcoxon tests, Friedman analysis, and all nine planned bootstrap sensitivity combinations (B = 1,000/5,000/10,000; seeds 42/123/2026). It also checked seven-condition complete blocks and wide/long pairing.

The run generated a `fixture` result bundle explicitly labeled “fabricated synthetic validation; not empirical data,” eight aggregate artifacts with SHA-256 sidecars and a checksum manifest, and three synthetic-watermarked figure pairs (PDF and 300-DPI PNG). The figures were visually inspected; axis labels, CI bars, legend, and log-scale replicate labels are readable. These fixture values and images are test evidence only, not research findings.

Validated aggregate artifacts:

- `dataset_summary.json`
- `screening_summary.json`
- `descriptive_statistics.csv`
- `paired_contrasts.csv`
- `bootstrap_sensitivity.csv`
- `missingness_sensitivity.csv`
- `measurement_reliability.csv`
- `analysis_metadata.json`
- `artifact_checksums.json` plus per-file `.sha256` sidecars

Synthetic artifacts are under ignored `results/ai_loss_e2/synthetic_validation/` and are not proposed for tracking as empirical results.

## F. CLI and Stage 4 commands

Executed successfully against the actual file, in metadata-only mode:

```powershell
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode inspect --input data/external/data.csv
```

Synthetic end-to-end validation:

```powershell
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode validate --output results/ai_loss_e2
```

After all applicable approvals and evidence have been reviewed, the intended real-data sequence is:

```powershell
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode inspect --input data/external/data.csv
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode prepare --input data/external/data.csv --manifest data/external/ai_loss_e2_manifest.json
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode analyze --input data/external/data.csv --manifest data/external/ai_loss_e2_manifest.json --output results/ai_loss_e2
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode sensitivity --input data/external/data.csv --manifest data/external/ai_loss_e2_manifest.json --output results/ai_loss_e2
```

The current repository profile remains draft and empirical execution disabled. The configured source commit is unverified, the manifest template contains placeholders, and data-use/privacy/consent/protocol/institutional approvals remain unresolved. The manifest binds an explicit `analysis_cohort_profile`; for the observable profile, its separate scope record must keep residence and AI-companion eligibility marked `unavailable_unresolved`, while independently documenting consent and data-use authority. Thus the real-data commands are available but will be blocked before row loading. Researcher selection of the dataset and topic is recorded in the project; it is not institutional or data-use approval. No empirical hypothesis test was run.

## G. Readiness status

| Area | Status | Evidence / remaining condition |
|---|---|---|
| Observable source-schema compatibility | **PASS** | Actual metadata check: 20/20 fields, no missing or duplicate headers. |
| Strict verified-eligibility schema | **NOT COMPATIBLE WITH THIS FILE** | Three custodian fields absent; retained for a reviewed release. |
| Pipeline implementation | **PASS FOR SYNTHETIC AND SCHEMA INSPECTION** | Both schemas and the observable cohort pipeline implemented; 97 tests pass. |
| Automated testing | **PASS** | 97/97 passed in Docker. |
| Synthetic end-to-end validation | **PASS** | All six contrasts, sensitivity variants, aggregate outputs, and three figure types generated. |
| Aggregate result generation | **PASS ON SYNTHETIC FIXTURE** | Eight aggregate files, per-file checksums, and a checksum manifest. |
| Stage 4 technical readiness | **CONDITIONAL** | CLI and statistical pipeline work; scope of observable cohort needs protocol review and the reviewed manifest gates must pass. |
| Real-data execution authorization | **NOT GRANTED / UNRESOLVED** | No real respondent values analyzed; do not execute the prepare/analyze/sensitivity commands yet. |

## Remaining concrete blockers

1. Verify the exact source repository commit and release provenance.
2. Resolve documented data-use rights, consent compatibility, privacy review, and institutional ethics determination.
3. Have the researcher/instructor/custodian review whether the observable-screening cohort supports the preserved RQs, given unavailable residence and AI-companion eligibility; approve and version the exact analysis scope before enabling execution.
4. Bind approval evidence and the exact dataset/config/protocol checksums in a completed manifest. Do not fill placeholders with assumptions.

No commit or push was made. No benchmark, paper, or historical result was modified.
