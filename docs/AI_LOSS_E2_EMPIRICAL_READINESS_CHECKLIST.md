# AI Loss E2 Empirical Readiness Checklist

**Historical checklist (Stage 3, 2025-12-15):** The NOT READY / `draft` / disabled statements and the proposed prerequisites below describe the pre-execution profile and are retained as the audit trail for that stage. They are not the current technical execution status.

**Current status (2026-12-16):** Stage 4/5 empirical analysis has been completed under the observable-screening profile. The frozen researcher-approved statistical protocol and technical readiness are recorded separately from external authorization status. Licensing/reuse, consent compatibility, exact local-file provenance, privacy basis, and institutional ethics remain unresolved or unverified. The instructor confirmation is researcher-reported and concerns course suitability only; it is not ethics or data-use approval. See the [current profile](../configs/profiles/ai_loss_e2.yaml), [Stage 4 results](empirical_revision/STAGE_4_EMPIRICAL_RESULTS.md), and [data governance record](empirical_revision/DATA_GOVERNANCE.md). No screening or privacy safeguard is relaxed by this status note.

## Required before a run

- [ ] Researcher approves the exact `ai-loss-e2-protocol-v1.1` document and any required ethics amendment; record approver, date, and protocol SHA-256 in a separate approval record.
- [ ] Data owner documents secondary-use authority and rights for this specific release; obtain a separate authorization record tied to the release SHA-256.
- [ ] Privacy reviewer approves de-identification, purpose limitation, output policy, retention, secure execution location, and the provisional minimum cell threshold of 10.
- [ ] Data custodian resolves the preregistered U.S.-residency requirement versus the visible R filter; supplies `study_population_eligible` and its derivation record.
- [ ] Data custodian implements and independently validates `ai_companion_eligible` against the exact pinned R app-name regex/exclusion predicate; only the derived flag is released.
- [ ] Custodian issues a random internal `participant_key`; confirms one row per participant and repeated-condition linkage; no crosswalk is delivered to the analysis team.
- [ ] Custodian creates the exact 44-column `ai-loss-e2-v1.1` CSV specified in the data contract; no app names, open text, residence, direct IDs, timestamps, or unreviewed fields.
- [ ] Release README records release ID, source URL, pinned source commit, encoding/delimiter, column dictionary, derivation rules, missingness semantics, and cryptographic checksum.
- [ ] Verify approved schema, policy, protocol and source revision match the repository profile. Prepare separate approval JSON evidence; do not rely on manifest booleans alone.
- [ ] Confirm secure destination has no raw-data Git path, output retention is approved, the image ID and runtime metadata are captured, and the working-tree fingerprint is saved.
- [ ] Run the fabricated fixture and full tests first. Verify the empirical command rejects a wrong checksum, unapproved field, fixture path, missing evidence, and disabled profile before respondent rows are loaded.

## Run controls after approval

- [ ] A named researcher changes profile/protocol state only after the approval record is complete and reviewed. This agent must not self-approve or make that change.
- [ ] Run the provenance gate, pre-read header/schema gate, privacy checks, checksum verification, source exclusions and custodian flags, two-item scoring, participant-preserving reshape, primary and sensitivity inference, source-method comparison, disclosure control, then aggregate reporting.
- [ ] Check every primary paired `n` meets the approved disclosure threshold. If not, block output; do not drop a contrast or alter analysis after seeing p-values.
- [ ] Verify there are no participant keys, row data, small counts, direct identifiers, or unreviewed outputs in result bundles, logs, figures, tables, or IEEE artifacts.
- [ ] Verify input checksum again after read, archive aggregate results and provenance, and record actual code fingerprint, dirty status, image ID, seeds, RAM/CPU limits and package versions.
- [ ] Researcher reviews all findings and limitations before adding empirical Results/Conclusion text or sharing the paper.

## Exact currently blocked command form

```powershell
$imageId = docker image inspect --format '{{.Id}}' ai-companion-markers
docker run --rm -e AI_LOSS_DOCKER_IMAGE_ID=$imageId -v "${PWD}:/work" -w /work ai-companion-markers bash scripts/run_all.sh --profile ai_loss_e2 --mode empirical --input /approved/private/e2.csv --manifest /approved/private/e2_manifest.json
```

The command must continue to fail until both the code profile and all external evidence are approved. Do not run it on original respondent records during Stage 4.
