# Stage 5 Paper Evidence Map

This map separates existing empirical evidence from new derivations and engineering experiments. Any Results claim in the paper should cite the corresponding row ID or artifact below.

| Claim / planned statement | Evidence class | Evidence location | Supported wording | Not supported |
|---|---|---|---|---|
| Prior publication reports elevated anticipated mourning for AI-companion loss relative to other technologies/entities, with effects summarized as `d=0.32–0.57`. | Published empirical summary, directly reported | `results/ai_loss_e2/stage5/tables/published_aggregate_evidence.csv`, `PUB-ABSTRACT-01`; publisher article [DOI](https://doi.org/10.1038/s41562-026-02569-3) | “The published abstract reports standardized effects in the range 0.32–0.57 for anticipated mourning comparisons.” | Treating this as our respondent-level result, interpreting it as protocol `d_z`, reconstructing individual contrasts or exact p-values. |
| The article reports seven surveys with 1,452 respondents in total. | Published empirical summary, directly reported | Publisher abstract [DOI](https://doi.org/10.1038/s41562-026-02569-3) | “Across seven surveys, the paper reports 1,452 respondents overall.” | Calling 1,452 the sample for E2 or any one contrast. |
| The public article links its supporting data and code to GitHub. | Publication availability statement | [Nature Human Behaviour article](https://doi.org/10.1038/s41562-026-02569-3) | “The article points to a public repository for data and analysis code.” | Inferring a license, lawful basis, or institutional privacy permission for our processing. |
| Repository documentation describes de-identification; public E2 folder lists source code and a CSV. | Repository statement and inventory | [Repository README](https://github.com/Ethical-Intelligence-Lab/ai_loss); [E2 folder](https://github.com/Ethical-Intelligence-Lab/ai_loss/tree/main/e2_mourning) | “The repository describes removing direct identifiers and free text.” | Claiming this project reviewed the respondent file or validated privacy status. We did not open it. |
| Protocol v1.1 specifies six paired contrasts, paired `d_z`, participant bootstrap, Holm and sensitivity analyses. | Proposed, approval-pending methodology | [`AI_LOSS_E2_ANALYSIS_PROTOCOL.md`](AI_LOSS_E2_ANALYSIS_PROTOCOL.md) | “We propose this plan for researcher approval.” | “Preregistered,” “approved,” or “empirically executed.” |
| Sequential and bounded-batch vectorized bootstrap produced maximum absolute difference 0.0 over the generated benchmark cases. | Synthetic-workload engineering experiment | `results/ai_loss_e2/stage5/tables/numerical_equivalence.csv`; benchmark bundle under `results/ai_loss_e2/benchmark/` | “The implementations were numerically identical in the tested synthetic workloads.” | Claiming equivalence for all data, code paths, software versions, or real respondent analyses. |
| Vectorized median speedup decreases from 8.38–10.08x at n=100 to 1.04–1.07x at n=5,000. | Synthetic-workload engineering experiment | `benchmark_comparison.csv`; `speedup_vs_participant_count.pdf` | State measured counts, resamples, and uncertainty; identify workload as fabricated. | Claiming a causal memory-bandwidth bottleneck or real study runtime improvement. |
| Additional peak RSS is roughly 21–29 MiB in tested subprofiles. | Synthetic-workload engineering experiment | `memory_comparison.csv` | Report the measured range and process RSS method. | Generalizing to other machines/limits or claiming memory equivalence universally. |
| Secondary-analysis route is Path B plus separate Path C computational evaluation; no respondent analysis occurred. | Governance decision / documented limitation | [`AI_LOSS_E2_AVAILABLE_DATA_DECISION.md`](AI_LOSS_E2_AVAILABLE_DATA_DECISION.md); local readiness checklist | “We analyze published aggregates and benchmark a computational method.” | “We reproduced the original study” or “we analyzed the E2 respondents.” |
| The source method and proposed paired estimand differ, and R/Python parity is unverified. | Source-code audit / limitation | [`AI_LOSS_E2_FINAL_EXPERIMENTAL_RESULTS.md`](AI_LOSS_E2_FINAL_EXPERIMENTAL_RESULTS.md); source [`e2.R`](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R) | Explain the different estimands and incomplete parity. | Comparing methods as if their estimands were interchangeable or ranking solely by p-values. |

The extractable direct publication quantities are tabulated in `published_aggregate_evidence.csv`. `supported_derived_statistics.csv` explicitly records that no paired E2 statistics can be validly derived from the extracted abstract. `published_vs_proposed_methodology.csv` contrasts the published scope and source method with protocol v1.1.

## Recommended paper framing

**Recommended title:** *Numerical Equivalence and Runtime Scaling of Participant-Level Bootstrap Inference: A Reproducible Framework Informed by Published AI Companion Mourning Evidence*.

Use published aggregate findings only for motivation and context; make the primary contribution computational. Suggested structure:

1. **Introduction:** summarize the published AI-companion loss and anticipated-mourning findings; state that their individual records are outside this project's authorized analysis scope; motivate reproducible participant-aware inference.
2. **Methodology:** describe the draft v1.1 estimand as a proposed application, then specify sequential and bounded-batch implementations of one bootstrap mean-difference step, batch size, seed, and paired benchmark design.
3. **Results:** first present numerical equivalence and synthetic-workload runtime/memory results; separately summarize the narrow published aggregate evidence without treating it as a new estimate.
4. **Discussion:** explain measured scaling patterns, bounded memory, and why the complexity remains `O(Bn)` for both implementations; label cache/bandwidth/allocation explanations as hypotheses.
5. **Limitations and conclusion:** note the synthetic workload, missing R parity, unavailable exact aggregate contrast statistics, no respondent-level authorization, draft protocol, platform-specific measurements, and lack of profiling for causal bottlenecks.

Do not include fixture-generated behavioral statistics in the paper's empirical Results.
