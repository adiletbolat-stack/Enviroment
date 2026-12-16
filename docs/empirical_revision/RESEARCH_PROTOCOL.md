# Anticipated Mourning of AI Companion Loss: A Bootstrap-Based Secondary Analysis

**Protocol version:** `ai-loss-e2-protocol-v1.2`  
**Status:** Researcher-approved and frozen before outcome inspection. This is a secondary-analysis protocol, not the original study's preregistration.  
**Historical pre-execution status (2025-12-15):** At protocol freeze, empirical execution was disabled pending clarification of data-use and institutional questions, and no participant outcome analysis had yet been run. This statement describes that earlier state, not current execution status.

**Current status (2026-12-16):** This frozen statistical protocol was subsequently executed under the observable-screening profile; completed results and robustness analyses are recorded in [Stage 4](STAGE_4_EMPIRICAL_RESULTS.md) and [Stage 5](STAGE_5_ROBUSTNESS_REPORT.md). The protocol remains researcher-approved and frozen. Technical execution readiness is distinct from external authorization status: licensing/reuse, consent compatibility, exact local-file provenance, privacy basis, and institutional ethics remain unresolved or unverified. The researcher-reported instructor confirmation concerns course suitability only and is not external approval. See the current [profile](../../configs/profiles/ai_loss_e2.yaml) and [data governance record](DATA_GOVERNANCE.md). This status annotation does not amend the statistical methods or screening rules.

**Course suitability:** The researcher reports that the course instructor confirmed this type of secondary analysis is suitable for the project. This records course-level suitability only; no exact quotation or written approval was supplied, and it is not an ethics exemption or data-use authorization.

This implementation-stage protocol supersedes the earlier v1.1 draft for future work. Historical protocol and readiness documents are preserved as project history.

## Objective and contribution

Estimate within-participant differences in anticipated mourning between the AI-companion condition and six comparison entities in the E2 survey. Add participant-level percentile bootstrap intervals, explicitly paired effect sizes, and prespecified robustness summaries to a reproducible secondary analysis. The original study already examined this comparison; this work is a reproduction and methodological extension, not a claim of a newly discovered comparative effect. Existing synthetic bootstrap benchmarks remain technical evidence only.

## Research questions

**RQ1 — Comparative anticipated mourning.** How does anticipated mourning for AI-companion loss differ from anticipated mourning for other entities when estimated using participant-level bootstrap inference?

**RQ2 — Robustness of empirical findings.** How sensitive are the estimated differences to alternative statistical methods and defensible sample-selection procedures?

## Outcome and design

The primary outcome is a two-item self-report score for anticipated response to a hypothetical loss scenario. This is not actual bereavement, clinical grief, depression, emotional dependency, loneliness, social isolation, or a psychiatric diagnosis. Seven within-participant conditions are defined in the analysis profile: AI companion (`aicomp`), favorite app (`app`), brand (`brand`), game character (`game`), voice assistant (`voice`), pet (`pet`), and car (`car`). Each item uses the documented 0–100 scale.

For participant *i* and condition *c*, a score is available only when both mourning items are valid:

\[
M_{ic} = (Y_{ic1}+Y_{ic2})/2.
\]

The six primary contrasts are AI companion minus each comparison condition. The estimand is the mean of valid participant-level differences, in 0–100 scale points; positive values indicate higher anticipated mourning for AI companion. Complete pairs are used separately for each contrast, and each contrast's denominator is reported.

## Hypotheses

For each of six contrasts *c*, the primary two-sided hypotheses are *H*₀: E(*D*ᵢc)=0 and *H*₁: E(*D*ᵢc)≠0. Holm correction controls family-wise error across the six primary paired tests at α=.05. The project distinguishes this testing plan from the source study's expectations. The six marginal bootstrap intervals are not simultaneous family-wise intervals.

## Sample-selection principles

Apply only documented source screening rules and custodian-verified eligibility fields when using the verified-original-eligibility profile. Missing or unknown values on a screening predicate fail that predicate conservatively and are counted in aggregate. Do not infer residence, consent, or companion eligibility from identifiers, free text, or other personal information. U.S.-residence eligibility, consent semantics, and the local release's suitability remain unresolved; the supplied 463 source records are not assumed to be 463 eligible participants. Until a reviewed allowlisted release establishes eligibility, do not claim reproduction of the preregistered population.

### Stage 3.1 schema and cohort clarification

The researcher has accepted the observable-screening profile as the proposed analytical cohort. It contains six documented screening rules and fourteen mourning items. A deterministic source-order index preserves row-level pairing but does not establish unique participants. This cohort does not verify U.S. residence or AI-companion eligibility and must not be interpreted as the preregistered eligible population. The target is the available survey cohort passing documented observable screening, qualified by unknown participant independence and eligibility. The stricter verified-original-eligibility profile remains available only for a custodian-reviewed release containing a unique participant key and both verified eligibility decisions. Technical schema compatibility and researcher acceptance do not establish rights to process the supplied file.

## Scope, limitations, and approvals

The data are observational, self-reported, and drawn from a selected online community. Construct validity, selection, missingness, and generalizability remain limitations. Bootstrap inference does not repair those limitations. Analyses are not causal. Usage characteristics are not primary research questions and are outside the required scope.

The researcher-approved methodology is frozen with the parameters in `STATISTICAL_ANALYSIS_PLAN.md`; changes after outcome inspection require a versioned amendment. Researcher approval is not pending. Licensing/reuse terms, consent compatibility, exact local-file provenance, and institutional ethics status remain unresolved or unverified. No specific applicable term or institutional policy prohibiting this local aggregate secondary analysis has been identified in the reviewed project materials; uncertainty is not treated as an established prohibition. The instructor confirmation is course-level only. The exact local-file SHA-256 is retained for reproducibility; no special authorization document bound to that checksum is required by the project configuration.

### Focused data-use and release evidence (2026-12-16)

The [article's data-availability statement](https://doi.org/10.1038/s41562-026-02569-3) points to the authors' [public GitHub repository](https://github.com/Ethical-Intelligence-Lab/ai_loss). Its README says released survey data are de-identified, but the [public E2 CSV](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/data.csv)'s header includes fields for direct identifiers and free text. No respondent rows were inspected for this check. The local file's recorded checksum is `41d5848a1d27f3b22f02015a21eec14ec09fdcfe8b0002cd3e60b0c046297dbf`; byte-level correspondence between that local file and an authorized, de-identified upstream release has not been established. The cited upstream commit exists, but that alone does not prove that this exact CSV is the commit's de-identified artifact. The repository listing exposes no dataset reuse license; [GitHub's licensing guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository) distinguishes public view/fork functionality from broader reuse permission.

Accordingly, licensing/reuse terms, consent compatibility, exact local-file provenance, and applicable institutional ethics status remain unresolved or unverified. This project has not identified a specific applicable term or institutional policy prohibiting the local aggregate secondary analysis. Uncertainty is recorded as uncertainty, not as an established prohibition. The course instructor's reported confirmation concerns course suitability only and is not an ethics waiver or data-rights determination. The project does not require an authorization document bound to the dataset hash.

### Execution-gate requirement classification

| Class | Requirements retained for observable-profile execution |
|---|---|
| Technical correctness | Exact local-file SHA-256; allowlist-only loading of the twenty analysis fields; strict scale/missingness checks; before/after hash check; aggregate-only outputs and disclosure safeguards. |
| Methodological | Frozen protocol; documented observable screening; researcher-accepted cohort scope; explicit limitations on unknown residence, companion eligibility, and participant uniqueness. |
| External status, not a technical gate absent an identified restriction | Licensing/reuse terms, consent compatibility, local-file provenance, and institutional ethics status remain unresolved or unverified. No applicable mandatory prohibition has been identified in the reviewed project materials. |
| Reproducibility | Record the exact local-file SHA-256, frozen protocol hash, schema/profile, and code fingerprint. Upstream commit-to-file correspondence remains unverified. |
| Strict-profile legacy | Unique participant key, verified residence eligibility, verified AI-companion eligibility, and exact reproduction of the preregistered cohort apply only to `verified_original_eligibility`; they are not required or inferred for `observable_screening`. Historical benchmark experiments are not an execution prerequisite. |

The public E2 file's current GitHub page reports a different line count from the supplied 463-record file, so exact equality with that current public copy is not established. The analysis uses only the supplied local file and does not silently substitute it.
