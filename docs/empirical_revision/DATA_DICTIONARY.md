# E2 Analytical Data Dictionary — Verified Candidates

**Historical specification (Stage 2–3, 2025-12-15):** The statement below that no analytical allowlist was authorized describes the pre-execution review and future-release proposal. It is not the current profile status. The subsequent observable-screening analysis used the twenty allowlisted analytical columns; identifiers and free text were excluded. External licensing/reuse, consent, provenance, privacy-basis, and institutional-ethics questions remain unresolved or unverified. See the [current profile](../../configs/profiles/ai_loss_e2.yaml), [Stage 4 results](STAGE_4_EMPIRICAL_RESULTS.md), and [governance record](DATA_GOVERNANCE.md).

This dictionary distinguishes headers observed in the researcher-provided local CSV from construct semantics documented by the preregistration and public E2 R script. It contains no row values. Because the local file includes potentially identifying/free-text fields and data-use authority is unresolved, no analytical column allowlist is authorized for this file. The allowlist below is a **future release specification**, not permission to process the existing copy.

## Outcome and repeated-condition fields

`c` ranges over `aicomp`, `app`, `brand`, `game`, `voice`, `pet`, and `car`. Exact item names are generated with these patterns.

| Field pattern | Construct / source wording | Type and documented range | Missingness / proposed transformation | Role / verification |
|---|---|---|---|---|
| `mourn_1_{c}_1` | “I would mourn the loss of my [entity].” | Numeric response; 0–100 scale, Strongly Disagree to Strongly Agree | No reverse scoring documented. Retain item-level missingness. | Primary item; names observed and wording confirmed by #199522 |
| `mourn_2_{c}_1` | “Life would have less meaning for me due to the loss of my [entity].” | Numeric response; same 0–100 scale | Composite only if both items are observed; original R arithmetic mean propagates missing values. | Primary item; names observed and wording confirmed by #199522 |
| `disap_1_{c}_1` | “I would be disappointed.” | Numeric response; 0–100 scale | No reverse scoring documented; two-item mean only with both items. | Secondary outcome; verified in preregistration and R script |
| `disap_2_{c}_1` | “I would feel frustrated.” | Numeric response; 0–100 scale | Same as above. | Secondary item; verified |
| `freq_{c}` | Average hours/week interacting with the entity (per preregistration) | Numeric, nonnegative hours/week; observed values/range not audited | Do not assume zero is missing; exact item wording and missing convention require questionnaire/codebook confirmation. | Usage measure; candidate available and used as ANCOVA covariate in R code |

The original script defines each composite as the arithmetic mean of its two items. The local proposed schema requires both items, but the final methodology must confirm this scoring and specify how out-of-range values, if any, are handled. The two items are not automatically a validated clinical scale; anticipated mourning is a hypothetical self-report outcome.

## Companion / Replika characteristics

| Header | Meaning supported by source | Type/range | Verification and limit |
|---|---|---|---|
| `months_rep` | Months in a Replika relationship | Numeric duration; nonnegative expected but exact allowed values not documented | Header observed; R script labels it Replika months and summarizes it. Do not generalize to all AI companions. |
| `hours_rep` | Replika engagement hours (the preregistration describes hours/day) | Numeric duration | Header is in local candidate schema; exact unit/wording must be matched against full questionnaire and process script. |
| `relationship_rep` | Reported relationship to Replika; R comments list friend/partner/mentor/“see how it goes” categories | Categorical | Source comments document categories; numeric/category codes need codebook confirmation. Replika-specific. |
| `subscription_rep` | Replika subscription status | Categorical; code comments list none/monthly/yearly/lifetime | Verify code mapping and reference date; Replika-specific. |
| `gender_rep` | Replika companion gender | Categorical | Mentioned in source script; exact question wording/codes require questionnaire. Replika-specific. |

These are not equivalent to general AI-companion intensity or relationship quality. The visible R script includes descriptive summaries; supplementary coverage in the final article remains to be checked.

## Demographic and screening fields

| Header(s) | Meaning/source | Type/range | Role and status |
|---|---|---|---|
| `age` | Participant age | Numeric; source script treats values >100 as invalid/missing for descriptive age | Covariate/descriptive only if justified; observed header; exact missing code needs codebook |
| `gender`, `ethnicity`, `edu` | Participant demographics | Categorical; E2 code comments list education categories 1–8 but other mappings need codebook | Do not infer labels from codes; optional covariates only with approved purpose |
| `Finished` | Survey completion flag; source filter retains value 1 | Categorical/boolean-like | Source exclusion field; local header observed |
| `att_1`, `att_2` | Attention checks; source retains value 2 for each | Categorical/numeric | Source filter; exact item wording needs questionnaire |
| `Q_RecaptchaScore` | Anti-bot score; source retains >0.5 | Numeric | Source filter; threshold confirmed in visible script |
| `Q_RelevantIDDuplicate` | Duplicate flag; source excludes string `true` | Categorical/string | Source filter; missing/unrecognized handling in source needs verification |
| `comp_1` | Comprehension check; source retains value 1 | Categorical/numeric | Source filter; preregistration supports comprehension check; exact answer mapping needs questionnaire |
| `consent` | Consent-related field in local CSV | Unknown | Observed header; meaning/value coding and whether collection-stage consent was valid are unresolved. Not used by visible E2 R script. Exclude until resolved. |

## Sensitive, administrative and free-text fields: excluded

The local file contains headers for direct identifiers/contact data, response IDs, timestamps, open-ended responses, entity names, and write-in demographic/relationship categories. Aggregate schema inspection found direct identifier/contact columns populated in two records, response IDs and timestamps populated throughout, and open text in 26 records. No values are reproduced here. Exclude all such fields from any future analysis input, logs, outputs and Git tracking. Entity-name/free-text fields are not needed for the proposed contrasts.

## Earlier 44-field proposal and Stage 2 primary allowlist

Stage 1 recorded the prior [44-field data contract](../AI_LOSS_E2_DATA_CONTRACT.md), which included disappointment and frequency. The Stage 2 23-field contract was intentionally stricter: participant key, six source screening fields, two custodian eligibility decisions, and fourteen mourning items. It did not fit the supplied CSV, which has all 20 observable fields and none of the three custodian-only fields. Stage 3.1 therefore supports two distinct profiles: `observable_screening` (20 actual source fields) and `verified_original_eligibility` (the stricter 23-field release). The source fields `participant_key`, `ai_companion_eligible`, and `study_population_eligible` are optional only under the observable profile; they are not synthesized. A deterministic source-order index preserves within-row pairing in memory, but does not verify that rows represent unique participants. The observable cohort does not establish consent, residence, or AI-companion eligibility and must not be described as the preregistered population.

## Sources

- [AsPredicted #199522](https://aspredicted.org/z9pb-wym7.pdf)
- [Public E2 script](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R)
- [Existing E2 data contract](../AI_LOSS_E2_DATA_CONTRACT.md)
- [Original repository data privacy statement](https://github.com/Ethical-Intelligence-Lab/ai_loss)
