# AI Loss E2 Data-Custodian Handoff Specification

**Release target:** proposed schema `ai-loss-e2-v1.1`; 44 fields. No empirical release has been accepted or analyzed.

## Required row unit and file

Provide one record per participant in an explicitly authorized UTF-8 CSV with a comma delimiter and header. Keep the linkage crosswalk outside the analysis environment. `participant_key` must be a randomly generated, non-derivable token with no embedded source ID. Do not send direct IDs, email, contact details, app names, free-text answers, residence values, dates/timestamps, IP/location fields, or unused demographics.

The exact accepted field list is enforced by `src/datasets/ai_loss/e2.py`:

1. `participant_key`.
2. Screening: `Finished`, `att_1`, `att_2`, `Q_RecaptchaScore`, `Q_RelevantIDDuplicate`, `comp_1`.
3. Derived binary decisions: `ai_companion_eligible`, `study_population_eligible`.
4. For each of `aicomp`, `app`, `brand`, `game`, `voice`, `pet`, `car`: `mourn_1_{condition}_1`, `mourn_2_{condition}_1`, `disap_1_{condition}_1`, `disap_2_{condition}_1`, `freq_{condition}`.

All fields are required. Extra columns are rejected. Screening and decision flags must be nonmissing. Duplicate flag accepts only `true`, `false`, `1`, or `0`. Items are nullable finite numbers in [0, 100]. Frequencies are nullable finite nonnegative hours/week. The adapter computes two-item means only when both items are present; it performs no imputation or outlier trimming.

## Required eligibility derivations

### Companion-category indicator

Derive `ai_companion_eligible` by applying the pinned audited E2 source rule to `aicomp_name`: lowercase, remove spaces, produce the listed source-script regular-expression indicators, and set the flag to 0 for the exact source exclusion set (`chatgpt`, `alexa`, `gemini`, `googleassistant`, `copilot`, `snapchat`, `zoom`, `chatgbt`, `cortana`, `siri`, `cahtgpt`, `neverused`, `notaware`, `donotinteract`, `don'tuse`, `don'thave`). Preserve the R script's substring/regex semantics and its explicit aliases. The custodian must validate the implementation on a synthetic test suite and document the exact R version/locale and regex behavior. Do not send `aicomp_name` or a per-category value to the pipeline.

### Study population indicator

The preregistration specified U.S. residence, while the visible R exclusion block does not apply that criterion. Resolve with the study team whether that criterion was enforced in the actual analyzed sample. Set `study_population_eligible` from the documented resolution and original enrollment evidence. Return only the binary decision and a provenance note; no residence or supporting respondent metadata.

### Source screening flags

Retain the source fields needed to reproduce the visible sequential filters: `Finished == 1`; both attention checks equal 2; reCAPTCHA score greater than 0.5; duplicate flag not true; and comprehension check equal to 1. No participant IDs or screening-failure row list should be released. The pipeline reports sequential counts only and suppresses counts below the approved disclosure minimum.

## Release documentation and evidence

Alongside (not inside) the CSV, provide a release note with a release identifier, immutable source repository commit, input file SHA-256, schema version, source-to-output data dictionary, derivation script/version, screening and missing-data semantics, documented population-eligibility resolution, and custodian contact/approver. Separately provide the human data-use authorization and protocol approval records requested by the manifest. These documents must be genuine and separately reviewed; this specification and the manifest are not authorization.

Before transfer, independently validate exact columns, row uniqueness, flag values, score ranges, frequency units, null behavior, both eligibility indicators, duplicate participant handling, and checksum. Do not send any original data during this engineering stage. Transfer only after the readiness checklist is complete using the institution-approved secure channel.
