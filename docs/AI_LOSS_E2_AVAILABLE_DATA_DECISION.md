# Stage 5 Available-Data Decision

**Decision date:** 2026-12-15  
**Selected route:** **Path B — published aggregate-data analysis**, with the already completed Path C engineering evaluation kept in a separate result bundle.  
**Respondent-level processing:** not authorized or performed.

## Evidence reviewed

| Material | What it establishes | What it does not establish |
|---|---|---|
| Publisher data/code statements | The article says supporting data and analysis code are available from the public project repository. | It does not grant this research project a particular secondary-use right or privacy basis. |
| Public repository README | The repository calls itself the data and code for the paper and says survey data were de-identified, with direct identifiers and participant free text removed. The E2 directory lists `data.csv`, `e2.R`, and `process.R`. | De-identification and public hosting alone do not establish unrestricted reuse, adequacy for this project's purpose, or institutional privacy approval. |
| Repository license information | No license file/notice was visible in the repository root listing reviewed. | No code or data license should be inferred from GitHub hosting. The code and dataset need separate rights review. |
| Publication rights | The article page says Springer Nature or its licensor holds exclusive publication rights under the publishing agreement. | The article license does not automatically govern the respondent dataset or code. |
| Preregistration | AsPredicted #199,522 describes the planned seven-condition within-subject design, anticipated-mourning items, intended sample target of 200, and U.S. residence eligibility. | It does not authorize a new analyst to process a respondent release or approve protocol v1.1. |
| Local release location | `data/external/` contains only `ai_loss_e2_manifest.template.json`; no analysis CSV or approval documents are present. | A template is not an authorization record or data release. |
| Local readiness gate | The profile remains `protocol_status: draft` and `empirical_execution_enabled: false`; the checklist has all human evidence gates unchecked. | The software gate cannot decide legal authority or supply human review. |

## Route rationale

The paper and supplement publicly report aggregate findings, so a bounded aggregate evidence summary is possible without opening participant-level rows. The accessible publication abstract reports a range of standardized anticipated-mourning effects (`d = 0.32–0.57`) for the relevant comparisons. The exact compatible paired statistics, the full six-test family p-values, and E2-specific sample size were not available in the abstract extraction used here. Accordingly, no paired `d_z`, standard error, confidence interval, p-value adjustment, or participant-level bootstrap interval was derived.

Path A remains closed because no project-specific data-use decision, privacy review, approved data release, protocol approval, population resolution, eligibility derivation, or institutional determination is recorded. The source repository describes de-identification, but that is not treated as permission to process. The published article, the code repository, and the respondent dataset are treated as separate rights objects.

Path C engineering results are valid for the generated workload and reported only as computational-method results. They are not empirical estimates about AI-companion users. The detailed availability limits and citation provenance are captured in the [final results](AI_LOSS_E2_FINAL_EXPERIMENTAL_RESULTS.md) and [paper evidence map](AI_LOSS_E2_PAPER_EVIDENCE_MAP.md).

## Sources

- [Publisher article and Data/Code Availability statements](https://doi.org/10.1038/s41562-026-02569-3)
- [Public AI Loss repository and README](https://github.com/Ethical-Intelligence-Lab/ai_loss)
- [Public E2 source script](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R)
- [E2 directory listing](https://github.com/Ethical-Intelligence-Lab/ai_loss/tree/main/e2_mourning)
- [AsPredicted preregistration #199,522](https://aspredicted.org/z9pb-wym7.pdf)
- [Stage 4 human-readiness checklist](AI_LOSS_E2_EMPIRICAL_READINESS_CHECKLIST.md)

The source code visible on the public `main` page was reviewed as a reference, but this pass could not independently confirm byte-for-byte parity with the configured historical source commit `2559483e3b7a794abef25861eefcdf769ad9cec9`. No original respondent data were downloaded, opened, or queried.
