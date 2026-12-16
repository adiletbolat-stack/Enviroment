# AI Loss E2 Data Contract

**Historical proposal (Stage 3, 2025-12-15):** This v1.1/44-field contract and its proposed/disabled status precede the executed v1.3 observable-screening profile. It is retained for design history and does not describe the current analytical schema or execution status. Current results and safeguards are documented in the [Stage 4 results](empirical_revision/STAGE_4_EMPIRICAL_RESULTS.md), [current profile](../configs/profiles/ai_loss_e2.yaml), and [governance record](empirical_revision/DATA_GOVERNANCE.md). External data-use and institutional questions remain unresolved; this note does not imply approval.

**Schema:** `ai-loss-e2-v1.1`  
**Status:** proposed; not approved.  
**Empirical execution:** disabled.

## Input and approved fields

The adapter reads one explicitly selected UTF-8 comma-separated file. It does not download, discover, or search for data. It checks the CSV header and exact allowlist before loading any respondent rows. Every field below is required; extra columns reject the file.

- `participant_key`: custodian-created random linkage token, one per participant, internal only, never emitted in reports.
- Source screening inputs: `Finished`, `att_1`, `att_2`, `Q_RecaptchaScore`, `Q_RelevantIDDuplicate`, `comp_1`.
- Custodian flags: `ai_companion_eligible` and `study_population_eligible` (each 0/1). They must be derived and documented outside this pipeline without releasing source app text, residence, contact details, or platform IDs.
- For each condition `aicomp`, `app`, `brand`, `game`, `voice`, `pet`, `car`: `mourn_1_{condition}_1`, `mourn_2_{condition}_1`, `disap_1_{condition}_1`, `disap_2_{condition}_1`, `freq_{condition}`.

The current schema contains 44 fields. Direct identifiers, emails, names, app-name free text, administrative metadata, residence values, unused demographics, timestamps, open text and all unreviewed fields are forbidden. A random pseudonymous key still requires custodian privacy review; schema allowlisting alone does not prove de-identification.

## Derivation requirements

The custodian must document the exact source predicate used for `ai_companion_eligible`: lowercase `aicomp_name`, remove spaces, create the source script's listed regex indicators, then apply the script's stated exclusion set. The mapping must be validated against the pinned audited R source commit. Do not replace it with a generic category judgment.

The preregistration specifies U.S. residence; the visible R exclusion block does not. The custodian must resolve whether the original analysis enforced this rule and confirm eligible sample membership through `study_population_eligible`. A written resolution is required; do not infer eligibility from missing demographic fields.

The pipeline separately applies `Finished == 1`, both attention checks equal 2, reCAPTCHA score greater than 0.5, duplicate flag not true, and comprehension check equal 1. Missing or unrecognized duplicate values reject the file. Numeric fields must be finite when present. Items must be in [0, 100]; frequencies must be finite and nonnegative. No upper frequency cap or outlier truncation is invented.

## Missingness and aggregate disclosure

Missing item values remain missing. A two-item composite is available only when both items are present. Each pairwise contrast uses complete pairs for those two conditions; the Friedman test uses complete seven-condition blocks. No imputation or listwise deletion across unrelated outcomes is performed by the proposed method.

Empirical artifact disclosure uses a provisional minimum cell threshold of 10. A planned mourning or disappointment contrast, Friedman complete-block test, or regression with fewer than 10 participants is not released; the empirical run is blocked rather than silently dropping that analysis. Exact screening, missingness, and score counts below 10 are suppressed as `<10`. The researcher/privacy reviewer must approve or replace this threshold before enabling the empirical profile. This threshold does not by itself constitute disclosure-risk approval.

No participant rows, keys, open text, screening-value rows, or small-cell tables may enter result bundles, logs, plots, or IEEE artifacts. Internal linkage data are held in memory only during the authorized run.

## Provenance and human evidence

The manifest records release ID, repository URL, immutable source commit, dataset SHA-256, schema/protocol versions and statuses, SHA-256 of the exact checked-in protocol content, data-use authorization, privacy review and separate approval-document references. The authorization JSON must name a decision, approver, approval time, rights basis and exact dataset hash. The protocol JSON must name a decision, approver, approval time, exact protocol version and matching protocol hash. The checks verify consistency and the presence of evidence; they cannot independently establish legal authority or authenticate a human signature.

The profile must separately be approved and enabled by an authorized researcher. The checked-in manifest template is deliberately incomplete and cannot authorize a run. SHA-256 is checked before and after read-only ingestion. Empirical mode rejects fixture/synthetic paths and only writes aggregate outputs after all gates pass.
