# Real Dataset Audit — Local E2 Copy

**Scope:** non-inferential structural and provenance audit only. No participant-level values, free text, outcome summaries, inferential estimates, or hypothesis tests were reported. The local CSV was not copied into the repository or sent to a remote service.

## Provenance and identity

| Item | Finding |
|---|---|
| Researcher-provided file | `C:\Users\Acer\Downloads\data.csv` |
| Observed file size | 193,128 bytes |
| SHA-256 | `41D5848A1D27F3B22F02015A21EEC14EC09FDCFE8B0002CD3E60B0C046297DBF` |
| Observed local modification time | 2026-12-16 14:09 (filesystem time); this is not verified retrieval time |
| Delimiter / encoding | Comma-separated; strict UTF-8 decode succeeded; no BOM |
| Parsed structure | 463 data records × 81 unique headers |
| Source path | `e2_mourning/data.csv` in [Ethical-Intelligence-Lab/ai_loss](https://github.com/Ethical-Intelligence-Lab/ai_loss/tree/main/e2_mourning) |
| Configured historical source commit | `2559483e3b7a794abef25861eefcdf769ad9cec9` in `configs/profiles/ai_loss_e2.yaml`; not independently fetched or verified in this stage |
| Exact release comparison | Not completed. The researcher copy has non-empty direct-identifier/free-text fields, whereas the public repository README says these classes were removed from released survey data. This establishes a material discrepancy with the stated de-identified release; it does not identify the file's exact source revision. |
| Git status of data | No `data.csv` is tracked in this project; local copy remains outside the repository |

The public repository README says the data are de-identified and that Prolific IDs, worker IDs, IP/geolocation, email, and participant free text/name fields are removed. The local file’s schema-level audit found these sensitive field categories present, with direct identifiers populated in two records and open-ended responses populated in 26 records. Response IDs and exact timestamps were populated across the file. No field values were printed or retained in this report. Entity-name/free-text fields are also present. Therefore this local copy must be treated as restricted raw data, not as the public de-identified release. No confirmed privacy breach is asserted: provenance and permission for this particular file are not established.

## Schema and repeated measures

The 81-header structure contains the expected candidate mourning and disappointment items, condition frequencies, demographics, attention/comprehension and platform-quality fields, Replika-specific fields, consent field, identifying/administrative fields, dates, open text, and entity-name text. Candidate analytical item names in the existing contract are present. There is no header whose name indicates country, residence, location, state, ZIP, or postal information. Consequently, the U.S.-residency eligibility criterion cannot be verified from the local schema.

The original R script defines seven conditions: `aicomp`, `app`, `brand`, `game`, `voice`, `pet`, and `car`; it calculates two-item mourning and disappointment means per condition and reshapes condition scores with participant rows retained. The preregistration describes a within-subject design. These sources support the intended repeated-measures structure, but the local row key’s uniqueness/linkage and full condition completion have not been audited or assumed.

## Eligibility and code comparison

AsPredicted #199522 specifies 200 planned recruits from the Replika Friends Facebook group, U.S. residence, two attention checks, and a comprehension check. In the public `e2.R`, visible screening code applies `Finished == 1`, `att_1 == 2` and `att_2 == 2`, `Q_RecaptchaScore > 0.5`, duplicate exclusion, and `comp_1 == 1`. It also removes entries classified as general-purpose assistants based on free-text app names. The visible E2 script has no explicit U.S.-residency filter. Public `process.R` exists but its content could not be retrieved in this audit; recruitment controls or external preprocessing therefore remain unverified. The local schema contains no country/residence field to resolve the discrepancy.

The original script creates each composite as `(item1 + item2) / 2`; missing on either item propagates to the composite. Paired tests then use complete pairs. The script does not visibly apply the `consent` field even though this field exists locally; survey consent may have been enforced outside the analysis script, but that is not verifiable here. The script reports frequency-adjusted ANOVAs, paired t-tests, `cohen.d(x,y)` without `paired=TRUE`, a Friedman check, and Wilcoxon signed-rank checks. CRAN documents `paired=FALSE` as the `effsize::cohen.d` default; verify the paper’s reported d metric against the complete final supplement before reuse.

## Data quality boundary

Not computed: valid-value counts, duplicate rows, screening attrition, consent-related exclusions, item missingness, range violations, complete-pair counts, complete seven-condition blocks, or candidate subgroup sizes. Those require row-level processing and an approved, privacy-reviewed release. Dimensions and header presence do not establish analytical suitability, exact sample membership, or eligibility. No outlier removal or imputation was performed.

## Decision

The local file is structurally suitable for exploring the intended E2 contrasts, but **not suitable for analysis or repository inclusion in its present state**. Exact source checksum parity is unverified, and sensitive fields are present. Request a custodian-issued, allowlisted and privacy-reviewed release tied to a documented source revision and checksum, along with an eligibility derivation that resolves U.S. residence. Keep current local data out of Git and all cloud/AI services. No substantive analyses should start until governance and institutional gates are cleared.

## Sources

- [Public E2 directory](https://github.com/Ethical-Intelligence-Lab/ai_loss/tree/main/e2_mourning)
- [Public repository data-privacy statement](https://github.com/Ethical-Intelligence-Lab/ai_loss)
- [E2 R script](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R)
- [AsPredicted #199522](https://aspredicted.org/z9pb-wym7.pdf)
- [Existing proposed data contract](../AI_LOSS_E2_DATA_CONTRACT.md)
