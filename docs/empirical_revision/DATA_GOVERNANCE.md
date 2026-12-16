# E2 Data Governance Assessment

## Decision

**Historical governance assessment (2025-12-15):** The NOT READY status below records the pre-execution assessment. Schema-only processing had identified direct-identifier/contact headers and free-text fields in the local copy; no participant values are reproduced here. Those observations and the earlier proposed gates are retained as the historical risk record.

**Current status (2026-12-16):** Stage 4/5 analysis has since been executed using the observable-screening profile and its allowlisted analytical columns. Technical execution readiness and external authorization are separate: licensing/reuse, consent compatibility, exact provenance, privacy basis, and institutional ethics remain unresolved or unverified. Researcher-reported instructor confirmation is limited to course suitability and is not formal approval. No specific applicable prohibition was identified in reviewed project materials; unresolved status is not represented as approval or as an established prohibition. Current safeguards remain: twenty-column allowlist, no identifiers or free text in analysis, within-row pairing, local participant-level handling, and aggregate-only exports. The stricter verified-eligibility profile remains a separate optional profile. See the [current profile](../../configs/profiles/ai_loss_e2.yaml) and [Stage 4 results](STAGE_4_EMPIRICAL_RESULTS.md).

## Rights and ethics

| Topic | Evidence | Assessment |
|---|---|---|
| Public access | Publisher data-availability statement points to the GitHub repository; E2 directory is publicly listed. | Access is established; reuse permission is not. |
| Dataset license | No repository-root or dataset-specific data license was visible in the reviewed GitHub file listing. | Unresolved; absence of a visible LICENSE is not proof that reuse is prohibited or allowed. Obtain a rights basis for this exact release. |
| Code license | No explicit license was visible in the reviewed root listing. | Treat code rights separately from dataset rights. |
| Article rights | Publisher article page supplies DOI, data/code statements and a subscription-content notice; full rights text could not be checked in this audit. | Article license does not automatically license respondent data. Verify publisher reuse terms separately. |
| Preregistration | AsPredicted #199522 is public, names a seven-condition survey plan and eligibility criteria. | It is not an authorization for a new analyst or a protocol approval for this project. |
| Participant consent | Local file has a `consent` header; visible E2 analysis script does not use it. The original questionnaire/consent notice was not reviewed. | The consent basis, purpose scope, and secondary-use compatibility remain unresolved. |
| Institutional review | Local protocol is marked draft and empirical execution disabled; no approval/exemption record was located. | Obtain the relevant institutional determination before use, even if a secondary-analysis exemption might apply. Do not presume the outcome. |
| Researcher preference | Prior project documentation states a preference not to contact original authors. | No author contact is recommended at this stage. Resolve via public terms, institution, data custodian, or an approved release process. |

## Privacy assessment

Public repository documentation states that its survey release removes direct identifiers, contact details, geolocation and participant free text. The supplied local copy contains columns in those categories and non-empty values in some rows. This is a material mismatch with the repository's de-identification description. It does not by itself prove a breach; chain of custody and authorization are unknown. Treat the local file as restricted and potentially identifiable.

### Proposed analytical allowlist (future release only)

The earlier 44-field proposal in [AI_LOSS_E2_DATA_CONTRACT.md](../AI_LOSS_E2_DATA_CONTRACT.md) included unused secondary outcomes and frequency. Stage 3.1 separates the source-compatible 20-field observable-screening schema from the stricter 23-field reviewed-release schema. The latter requires a custodian-generated key and two verified eligibility decisions; the former does not invent these. Both use a selective source allowlist and exclude identifiers, contact details, response IDs, IP/location, timestamps, open text, entity-name text, disappointment, frequency, and unused demographics. The observable profile's source-order index is internal and does not establish unique participants. Technical compatibility does not grant data-use authorization. Consent scope, data rights, privacy review, and institutional determination remain unresolved.

### Storage, access and Git controls

- The researcher has placed the same source file at `data/external/data.csv` in the local workspace. It is ignored by both `.gitignore` and `.dockerignore` and is not tracked. Keep it local; verify these exclusions before any packaging or transfer, and do not stage it.
- Do not print, copy, commit, or transmit row-level data, identifiers, free text, or exact timestamps.
- Preserve checksum and provenance metadata separately; checksum is not permission to use.
- The repository `.gitignore` excludes most raw/interim data and `data/external/*` except the manifest template, but it explicitly re-includes `data/raw/test_run.jsonl`. Treat that as a legacy project-specific exception, not a safe destination for E2 data. Keep the E2 release outside tracked paths.
- The current E2 data contract rejects extra fields before reading rows and blocks empirical execution without approval evidence; retain that gate. The source is physically present under the repository workspace but ignored and untracked (`raw_data_in_repository: true`, `raw_data_git_tracked: false`). Profile status remains `draft`; data-use authorization and a privacy-reviewed release are pending, and empirical execution remains disabled.
- Apply access controls, encryption, retention and deletion rules under the institutional decision. Do not redistribute any version of participant-level data.

## Blockers before analysis

1. Establish exact provenance and compare the supplied file with a custodian-approved, de-identified release and SHA-256.
2. Obtain a documented data-use basis for this exact release; separately verify data and code licensing.
3. Resolve participant consent scope and institutional review/exemption requirements.
4. For `verified_original_eligibility`, resolve U.S.-residency and companion eligibility through custodian-reviewed flags without exporting residence or app-name values. For `observable_screening`, document these as unresolved and approve the restricted cohort scope; do not claim the preregistered population.
5. For the strict profile, issue a reviewed allowlisted file and establish a unique participant key. For the observable profile, preserve within-row linkage but make no participant-uniqueness claim.
6. Approve minimum cell size, outputs, retention, storage, and disclosure controls.

Until all applicable conditions are met, do not run empirical mode or calculate outcome-related summaries. If clearance cannot be obtained, use published aggregates or request approval to identify another eligible dataset; do not switch datasets unilaterally.

## Sources

- [Publisher data availability statement](https://doi.org/10.1038/s41562-026-02569-3)
- [Original repository README/data-privacy statement](https://github.com/Ethical-Intelligence-Lab/ai_loss)
- [E2 preregistration](https://aspredicted.org/z9pb-wym7.pdf)
- [Existing data contract](../AI_LOSS_E2_DATA_CONTRACT.md)
- [Existing empirical readiness checklist](../AI_LOSS_E2_EMPIRICAL_READINESS_CHECKLIST.md)
