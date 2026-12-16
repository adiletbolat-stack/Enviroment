# Response to Reviewers — P352

**Revised manuscript:** Computational Efficiency of Participant-Level Bootstrap Inference in Repeated-Measures Surveys  
**Authors:** Anna Merkulova and Adilet Bolat · Narxoz University, SCOM3001

We thank both reviewers for their careful assessment of P352. Their comments identify substantive weaknesses in the original content-analysis design. With the instructor’s approval, the project was redirected to a controlled computational study of participant-level bootstrap inference in repeated-measures surveys. The former psychological hypotheses and synthetic marker results are not carried forward as empirical claims. The responses below distinguish revisions within the new scope from requests that no longer apply. This document does not assert that the original behavioral study has been completed or that the reviewers have approved the revised paper.

**Response tracking:** 34 comments; 22 addressed within revised scope, 9 superseded, 3 partially addressed / limitations remain. These are author-side assessments, not reviewer acceptance.

## Reviewer 1

### M1. Synthetic validation and generator
**Status:** Partially addressed / limitation remains  
**Response:** We replaced the behavioral analysis with a controlled computational benchmark. Table I specifies normally distributed differences (mean 0.15, SD 1.2), seed 42, 12 workloads and repetitions. Both kernels receive identical indices; numerical differences are zero in the tested grid, including a separate full run. Null-effect recovery, Type I error, power and interval coverage have not been evaluated; numerical agreement is not statistical validation.  
**Location:** pp. 1–3, Abstract, II-D, Table I, III-A/D; pp. 3–4, IV.

### M2. Research questions and sampling frame
**Status:** Superseded by scope change  
**Response:** The revised title and RQ1–RQ3 concern algorithm equivalence, runtime and memory. The student/public-post sampling frame and duration categories have been removed rather than assumed. The participant counts are workload parameters, not numbers of recruited respondents. The proposed survey application is identified as unexecuted.  
**Location:** p. 1, Title, Abstract, I, II-A; p. 2, Table I.

### M3. Marker definitions and duration
**Status:** Superseded by scope change  
**Response:** The dependence/avoidance codebook, duration extraction and psychometric validation are no longer part of the study. Equations (1)–(4) instead define the paired composite, difference, estimator and percentile interval, including the fixed complete-pair assumption. We provide implementation documentation and a repository link. No marker validity study is claimed.  
**Location:** pp. 1–2, II-A–C, Eqs. (1)–(4); p. 3, III-D.

### M4. Inter-coder reliability
**Status:** Superseded by scope change  
**Response:** We removed the proposed Cohen’s kappa threshold and human text-coding workflow. Krippendorff’s alpha, coder training and a double-coded sample would be relevant to the abandoned content-analysis design, not to this benchmark. Algorithm equivalence tests are reported instead, but they are not substitutes for annotation reliability.  
**Location:** pp. 2–3, II-C/D, III-A; pp. 3–4, IV.

### M5. Statistical modelling and multiplicity
**Status:** Superseded by scope change  
**Response:** The original skewed marker-rate OLS, Spearman and duration-group tests are no longer used; their assumptions, covariates, sidedness and power are not retrospectively resolved. We define a paired bootstrap and a separate percentile interval for paired speedup ratios. Holm correction is specified only in the unexecuted six-contrast survey protocol. Benchmark intervals are not simultaneous across configurations.  
**Location:** p. 2, II-B–D; pp. 3–4, IV.

### M6. Ethics and data governance
**Status:** Addressed in revised scope  
**Response:** No human records or public posts were processed for the revised experiments. The manuscript states that the empirical protocol is unapproved and requires authorized access and approval before execution. The repository documents that empirical mode remains disabled and restricted inputs must not be published. We claim neither ethics clearance nor de-identification of a collected corpus.  
**Location:** pp. 1, 3–4, Abstract, IV (Data availability); README; docs/AI_LOSS_E2_ANALYSIS_PROTOCOL.md.

### m1. Mislabelled author-level figure
**Status:** Addressed in revised scope  
**Response:** The old marker plot has been replaced. The new figures explicitly label fabricated participant workloads and measured computational outcomes; simulated participants are not presented as real authors.  
**Location:** p. 3, Figs. 2–3 and captions.

### m2. Incomplete figure and outlier
**Status:** Addressed in revised scope  
**Response:** The obsolete single-panel dependence plot is no longer included. Figure 2 reports speedup with confidence intervals across workload sizes; Figure 3 compares sequential and vectorized runtime. The old outlier and proposed duration scatter plot are not applicable to the revised study.  
**Location:** p. 3, III-B/C, Figs. 2–3.

### m3. Misleading baseline comparison
**Status:** Addressed in revised scope  
**Response:** Table II now reports a genuine baseline comparison: sequential and vectorized implementations of the same estimator. It includes median latencies in milliseconds and median paired speedups with 95% intervals. No comparison between Spearman and OLS is described as a baseline.  
**Location:** p. 2, II-C/D; p. 3, Table II and III-B.

### m4. Secondary test results
**Status:** Superseded by scope change  
**Response:** The original Kruskal–Wallis and Jonckheere–Terpstra tests were removed with the behavioral research questions. The revised results report numerical agreement, runtime and RSS, with machine-readable evidence for all 12 workloads. No obsolete p-values are retained.  
**Location:** p. 3, III-A–D; reports/ieee/stage6_bootstrap/evidence/.

### m5. Terminology and definitions
**Status:** Addressed in revised scope  
**Response:** The revised paper consistently uses participant-level resampling, paired mean difference, sequential baseline and bounded-batch vectorization. The conflicting emotional attachment/dependence and isolation/avoidance terms are no longer outcome labels. The paired quantities and workload parameters are defined explicitly.  
**Location:** pp. 1–2, Title, I, II-B/C, Table I.

### m6. Introduction and gap
**Status:** Addressed in revised scope  
**Response:** Section I-A now discusses existing vectorized and scalable bootstrap approaches, then defines the narrower comparison of a fixed paired-mean kernel. AI-companion loss is a motivating application, not empirical evidence. The methods describe fabricated inputs, and the contribution is a controlled benchmark rather than a new resampling invention.  
**Location:** p. 1, I–I-A, II-A; refs. [12]–[20].

### m7. Unrelated software benchmark sentence
**Status:** Addressed in revised scope  
**Response:** The old digression has been removed. Computational performance is now the explicit research subject, so the benchmark is directly connected to all three revised research questions.  
**Location:** pp. 1–3, I, II-D, III.

### m8. Repetition and short Discussion
**Status:** Addressed in revised scope  
**Response:** The results and discussion now analyze timing, scaling, uncertainty, memory and the separate verification run. Limitations distinguish computational evidence from untested behavioral and statistical claims. Repeated warnings about the old synthetic psychological dataset have been replaced with scope-specific disclosures.  
**Location:** pp. 3–4, III–IV.

### m9. Workflow detail
**Status:** Addressed in revised scope  
**Response:** Figure 1 now shows shared paired differences, identical seeded index batches, both implementation paths, stored estimates and the percentile interval. Table I specifies workload sizes and repetitions. The old text-screening flow and duration/session extraction are no longer part of the experiment.  
**Location:** p. 2, Fig. 1, Table I, II-C/D.

### m10. Typography
**Status:** Addressed in revised scope  
**Response:** The two identified expressions with stray spaces are absent from the rewritten manuscript. The revised manuscript uses new terminology, numbered equations, tables, figures and references.  
**Location:** pp. 1–4, revised manuscript.

## Reviewer 2

### M1. Synthetic-data validation
**Status:** Partially addressed / limitation remains  
**Response:** We agree that running an algorithm on artificial behavioral data does not validate psychological hypotheses or statistical coverage. The revised experiment uses explicitly defined synthetic normal vectors as engineering workloads. Shared indices isolate implementation differences; all tested outputs agree, and a separate run of the workload grid confirms this result. Null scenarios, Type I error, power and coverage remain outside the revised benchmark.  
**Location:** pp. 1–3, Abstract, II-D, Table I, III-A/D; pp. 3–4, IV.

### M2. Constructs, codebook and sampling
**Status:** Superseded by scope change  
**Response:** The original text constructs, student-status inference and duration sampling rules are not used. The revised paper defines a paired mean estimator for a proposed survey example and specifies the generated workload distribution and sizes. The proposed survey protocol is separately documented and remains unapproved; no real sample or codebook is asserted.  
**Location:** pp. 1–2, II-A–D, Eqs. (1)–(4); docs/AI_LOSS_E2_ANALYSIS_PROTOCOL.md.

### M3. Sign inconsistency and predictor coding
**Status:** Superseded by scope change  
**Response:** The earlier correlation and regression coefficients, their sign reversal and the associated outlier analysis are not carried forward. The revised questions compare two computations of the same estimator using the same indices; numerical agreement is assessed directly. We do not claim that the old Spearman/OLS inconsistency was diagnosed.  
**Location:** pp. 1–3, I, II-B/C, III-A.

### M4. Statistical choices
**Status:** Superseded by scope change  
**Response:** The original one-sided tests and rate-based OLS have been retired. The new methodology defines percentile intervals for the participant estimator and for median paired speedup, specifying 10,000 resamples for the latter. Holm correction appears only in the planned survey analysis, not as an applied correction to the benchmark. Coverage and cross-configuration multiplicity are not established.  
**Location:** p. 2, II-B/D; pp. 3–4, IV.

### M5. Baseline and empirical evidence
**Status:** Addressed in revised scope  
**Response:** We introduced a sequential baseline and bounded-batch vectorized implementation for the same paired estimator. The 12-workload comparison reports equivalence, paired timing and memory; the title now promises computational rather than psychological findings. No real pilot corpus or lexicon validation was conducted, because the approved revised scope is computational.  
**Location:** p. 1, Title, I-A; p. 2, II-C/D; p. 3, III, Table II.

### M6. Ethics and data governance
**Status:** Addressed in revised scope  
**Response:** The revised experiment processes fabricated workload vectors only. The manuscript and repository distinguish the unapproved survey protocol from the executable synthetic benchmark. Respondent data, approvals and credentials must stay outside the public project. Authorized access and approval are prerequisites for empirical execution; neither is claimed.  
**Location:** pp. 1, 3–4, Abstract, IV (Data availability); README; docs/AI_LOSS_E2_ANALYSIS_PROTOCOL.md.

### M7. Reliability plan
**Status:** Superseded by scope change  
**Response:** The previous coding-reliability plan has been removed, not treated as completed. The new experiment requires no human annotation. Fixed-index checks, output agreement and regression tests address implementation correctness only; they cannot establish inter-coder reliability or psychometric validity.  
**Location:** pp. 2–3, II-B–D, III-A; pp. 3–4, IV.

### M8. Gap and related work
**Status:** Addressed in revised scope  
**Response:** Section I-A discusses Chaibub Neto’s prior vectorization study and scalable bootstrap alternatives, distinguishing them from full-size bounded-batch resampling of a fixed paired contrast. The bibliography now contains 22 sources, including cluster/bootstrap theory, array programming, benchmarking and reproducibility. The requested behavioral-method literature is no longer central to the revised research gap; AI-companion work remains motivational.  
**Location:** p. 1, I-A; pp. 2–4, II–IV; refs. [1]–[22].

### m1. RQ numbering
**Status:** Addressed in revised scope  
**Response:** The revised manuscript explicitly lists RQ1 (numerical agreement), RQ2 (runtime) and RQ3 (scaling and memory). The conclusion answers each question.  
**Location:** p. 1, I; p. 4, IV.

### m2. Terminology drift
**Status:** Addressed in revised scope  
**Response:** We removed the conflicting isolation/avoidance outcome labels. The title, index terms, equations and results consistently describe a paired-mean bootstrap computation and its performance. The motivating anticipated-mourning composite is not described as a clinical diagnosis.  
**Location:** pp. 1–2, Title, Index Terms, II-A/B.

### m3. Figure 2 formatting and outlier
**Status:** Addressed in revised scope  
**Response:** The old dependence-marker figure has been replaced by a labelled workload-speedup plot with 95% intervals and a separate two-panel runtime figure. The former duration-group outlier and group sizes do not belong to the current experiment. Workload participant counts are shown on the horizontal axes.  
**Location:** p. 3, Figs. 2–3.

### m4. Table placement and units
**Status:** Addressed in revised scope  
**Response:** Table I is introduced in II before its placement, and Table II is introduced in III-B. Table II reports latency in milliseconds and paired-speedup ratios with 95% intervals. The full evidence includes latency IQR summaries; the old marker-rate quartiles no longer apply. IEEE float placement is retained.  
**Location:** pp. 1–2, II, Table I; p. 3, III-B, Table II; evidence/benchmark_comparison.csv.

### m5. Abstract structure
**Status:** Addressed in revised scope  
**Response:** The revised abstract is a single paragraph describing the question, controlled workloads, methods, key findings and scope limits. It reports the computational results without the obsolete Cliff’s delta, Spearman or OLS p-values.  
**Location:** p. 1, Abstract.

### m6. Unrelated benchmark remark
**Status:** Addressed in revised scope  
**Response:** The former remark has been removed. The computational comparison is now the central experiment rather than unrelated supporting material.  
**Location:** pp. 1–3, I–III.

### m7. Unavailable internal artefacts
**Status:** Partially addressed / limitation remains  
**Response:** The camera-ready paper includes the public repository URL, and the local revised package contains code, configuration, a reproducibility guide and machine-readable evidence. A separate verification bundle includes raw paired timings; original per-pair timings remain unavailable. The camera-ready files are not an anonymized supplement. Publication of the latest local revision is still pending.  
**Location:** p. 3, III-D; p. 4, IV (Data availability); README; evidence/verification_full/.

### m8. Repeated results
**Status:** Addressed in revised scope  
**Response:** The revised abstract summarizes the principal findings; Section III provides the evidence and interpretation, and Section IV states limitations and answers the RQs. The obsolete repeated synthetic behavioral findings are removed.  
**Location:** pp. 1, 3–4, Abstract, III–IV.

### m9. Generic Discussion statements
**Status:** Addressed in revised scope  
**Response:** The discussion is now tied to the measured decline in relative speedup, the distinction between median paired ratios and ratios of medians, RSS observations, and the fixed batch-size trade-off. Cache and bandwidth explanations are presented as possibilities, not measured mechanisms.  
**Location:** pp. 3–4, III-B–D, IV.

### m10. Typography and bibliographic entries
**Status:** Addressed in revised scope  
**Response:** The old isolation and Kruskal–Wallis strings and the identified old reference titles are absent from the rewritten paper. The expanded bibliography uses the updated source list and consistent citation numbering. We do not claim a new independent verification of every bibliographic field in this response.  
**Location:** pp. 1–4, revised manuscript; p. 4, References; references.bib.

## Remaining checks
Remaining limitations and submission checks: The original per-pair timing logs are unavailable; a separate verification run retains 1,200 pairs. No human data were analyzed, no empirical approval is claimed, and statistical coverage/power and independent library comparisons remain untested. The revised local repository must still be published and checked against the submitted PDF. No earlier Task 5 response letter was located in the supplied Stage 3 archive; the authors should compare any separately submitted promises against this response before submission.

## Source documents
- P352_Review_1.pdf (4 pages), P352_Review_2.pdf (3 pages).
- Revised manuscript: reports/ieee/stage6_bootstrap/main.pdf (4 pages).
- Stage 3 repository: README.md, docs/AI_LOSS_E2_ANALYSIS_PROTOCOL.md, docs/FINAL_PAPER_REVISION_REPORT.md and stage6_bootstrap/evidence/.
