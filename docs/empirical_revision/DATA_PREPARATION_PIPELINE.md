# E2 Data Preparation Pipeline

**Study:** Anticipated Mourning of AI Companion Loss: A Bootstrap-Based Secondary Analysis  
**Status:** Implemented for reviewed allowlist schemas and synthetic validation. Real-data preparation remains gated.

## Input and provenance

Configured local path: `data/external/data.csv`. Metadata inspection found 463 CSV records, 81 headers, no duplicate headers, and SHA-256 `41D5848A1D27F3B22F02015A21EEC14EC09FDCFE8B0002CD3E60B0C046297DBF`. These are file metadata, not eligible-sample counts or outcomes. Git ignores the file, and `.dockerignore` excludes `data/external/` from image builds. Its headers satisfy the 20-field observable-screening schema; the stricter reviewed-release schema is incompatible because the source lacks the pseudonymous key and two custodian eligibility fields. The CLI metadata inspection reads CSV record structure only. No participant values have been loaded into analysis and no empirical analysis has been performed.

## Allowlist and strict minimization

`src/datasets/ai_loss/e2.py` uses `pandas.read_csv(..., usecols=...)` and supports two separate input schemas. The observable-screening schema requires six documented screening fields plus fourteen mourning items. The reviewed-release schema additionally requires a custodian-generated participant key and two verified eligibility fields. Those three fields are optional only for the observable-screening profile; they are never generated. Disappointment, frequency, identifiers, consent codes, app-name text, and other source columns are excluded before materialization. `prepare_frame` rejects in-memory tables with unreviewed fields.

Never load identifiers, contact information, names, response IDs, exact timestamps, IP/location, free text, entity-name text, or unnecessary demographics. The raw file has 20 observable-schema headers; 61 source columns fall outside the reviewed allowlists and are excluded. A deterministic internal source-row index preserves within-row pairing for this profile; it is based only on source order, remains in memory, does not establish participant uniqueness, and cannot be emitted in result bundles. The observable cohort is not the preregistered eligible sample: consent semantics, U.S. residence, and AI-companion eligibility remain unresolved. The reviewed-release profile remains available for an allowlisted custodian release.

## Validation, screening, and scoring

File inspection checks path, UTF-8, CSV structure, duplicate headers, dimensions, SHA-256, and required allowlist headers. The dimension pass parses each CSV record only to count it; it never retains or emits field values. Raw extra headers do not enter the analysis DataFrame. Preparation requires the complete approved allowlist and rejects malformed numeric conversions, non-finite values, and out-of-range 0–100 mourning items. It never clips or imputes.

The `observable_screening` profile applies only source fields verified in the existing E2 script/documentation: `Finished == 1`, `att_1 == 2`, `att_2 == 2`, `Q_RecaptchaScore > 0.5`, `Q_RelevantIDDuplicate` not true, and `comp_1 == 1`. Missing and unknown screening values fail the relevant rule conservatively; an unknown duplicate flag is excluded. Sequential exclusions and overlapping failures are separate aggregates. The `verified_original_eligibility` profile adds custodian-derived companion and population eligibility flags. The observable profile does not infer either flag, residence, or consent. The initial 463 source records are not an eligible-participant count.

Composite scores require two valid items. The pipeline retains missing values, builds seven condition scores and six AI-minus-comparator paired differences, and reports contrast-specific complete-pair counts. Reliability summaries include inter-item correlation and Spearman–Brown with explicit degenerate cases. Participant-level representations remain in memory; only aggregate output is allowed by default.

## Privacy and execution modes

Schema compatibility and authorization are independent. Schema-only inspection and synthetic fixture validation do not evaluate or grant authorization. Real-data preparation and analysis remain blocked while the repository profile is draft or any applicable data-use, protocol, consent/privacy, or institutional review evidence is unresolved. Do not represent the observable profile as a reproduction of the preregistered population. Raw and processed respondent data remain outside tracked paths.

## Commands

Run from repository root in the required container:

```powershell
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode inspect --input data/external/data.csv
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode validate
```

The first command emits only aggregate metadata and schema compatibility. `validate` uses fabricated in-memory fixtures. The following are gated and are not currently runnable against the supplied source file:

```powershell
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode prepare --input data/external/data.csv --manifest data/external/ai_loss_e2_manifest.json
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode analyze --input data/external/data.csv --manifest data/external/ai_loss_e2_manifest.json
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode sensitivity --input data/external/data.csv --manifest data/external/ai_loss_e2_manifest.json
```

Empirical mode requires the researcher-approved frozen protocol and genuine, release-specific evidence tied to the exact input SHA-256 and protocol hash. The manifest records references and determinations for applicable reuse/consent rights, privacy handling, and the institution's decision; references may point to one or more genuine sources. The manifest is an internal index, not an approval. Do not require a special evidence-document format or imply approval from a template. Exact upstream commit-to-file correspondence is recorded when known but is not an execution gate for the observable profile.
