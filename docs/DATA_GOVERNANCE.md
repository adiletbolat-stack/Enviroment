# Data governance and privacy

## Dataset and scope

The study uses a locally supplied secondary copy of the AI Loss E2 survey. The source file is not included in the repository. The analyzed file's SHA-256 is recorded in evidence/empirical/metadata/analysis_configuration.json for reproducibility. Hash matching does not independently establish which upstream release the file came from.

The researcher reports that the course instructor confirmed the suitability of this type of secondary analysis for the course. This is a report about course suitability; it is not formal institutional ethics approval, data-use permission, or a determination that consent covers this analysis.

## Implemented technical safeguards

- The source CSV stays local, is ignored by Git, and is excluded from the Docker build context.
- The loader materializes only the 20 allowlisted analytical fields from the 81-field source.
- Identifiers, contact and response IDs, respondent-associated timestamps, free text, and other unneeded fields are excluded.
- Within-record paired observations are preserved for the six contrasts.
- Participant-level rows and intermediate scores remain local.
- Public evidence consists of aggregate statistics and figures reviewed against the k = 10 disclosure threshold.
- No source survey records or individual responses are committed or included in the submission package.
- The verified-eligibility profile remains a separate optional analytical profile; it is not conflated with observable screening.

The statistical cohort contains 120 observable screened records. These records are not independently verified unique participants. Intermediate screening cells that could support reconstruction are not published.

## Unresolved external conditions

The following questions remain unresolved or unverified:

- Exact correspondence of the supplied CSV to a particular upstream AI Loss revision.
- Licensing and dataset reuse terms.
- Compatibility of the original consent with this secondary analysis and aggregate release.
- Applicable privacy-handling basis.
- Institutional ethics determination.
- Original participant eligibility and uniqueness.
- Strict verified-eligibility sensitivity, which requires custodian-derived fields.

Unverified conditions are not represented as established prohibitions. No applicable institutional policy, dataset term, or external rule requiring a special SHA-256-bound authorization document was identified in this repository. The checksum is retained for reproducibility and input integrity. Any external rule that applies to the researcher should be documented by its actual source before changing the execution or release status.

Technical safeguards do not themselves create permission to process or publicly distribute data. Before public release, the researcher should resolve any applicable rights, consent, privacy, and institutional requirements. Aggregate statistics do not grant permission to redistribute the source dataset.
