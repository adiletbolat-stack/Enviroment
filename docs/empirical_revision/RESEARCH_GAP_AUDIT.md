# Research Gap Audit — AI Loss E2

**Audit stage:** Stage 1; no hypothesis tests, outcome estimates, or new empirical analyses were performed.  
**Audit base:** repository branch `feat/ai-loss-empirical-analysis`, created from clean `main` at `f8bb044d4d5f6273813bd1dd174ffa018f2920aa` (same as `origin/main`).  
**Evidence limits:** the publisher page and abstract are accessible; the full Nature article and supplement were not retrievable in this review. Public repository files `README.md` and `e2_mourning/e2.R`, the AsPredicted record, and the repository's existing audit documents were reviewed. The content of public `process.R` was not retrievable. The article’s Supplementary Information is described as covering studies 2–3 user characteristics and demographic-matching analyses, but individual tables could not be checked.

## Original study

De Freitas, Castelo, Uğuralp, and Uğuralp, “Mourning the loss of AI companions,” *Nature Human Behaviour* (version of record 3 September 2026), DOI [10.1038/s41562-026-02569-3](https://doi.org/10.1038/s41562-026-02569-3), develops an attachment-based account of separation distress after company-initiated AI changes. The publisher abstract reports two natural experiments and seven surveys (1,452 participants across surveys) and reports that anticipated mourning for Replika exceeded other technologies (standardized effects reported in the abstract range d=0.32–0.57). These are published findings, not results from this project.

The E2 dataset and preregistration appear to map to the central within-person comparative anticipated-mourning survey: the preregistration compares a favorite AI companion with a favorite app, brand, game character, voice assistant, pet, and car. Exact mapping to the final published study remains unverified because the full paper and supplement were not available for review. The preregistered outcomes are two-item mourning and disappointment scales, answered on 0–100 response scales; disappointment precedes mourning and the mourning item order is randomized. Planned analyses are ANCOVAs with entity-specific hours/week as a covariate and AI-versus-other post-hoc t-tests. The plan states a target of 200 people recruited from the Replika Friends Facebook group, two attention checks, and U.S. residence eligibility. [AsPredicted #199522](https://aspredicted.org/z9pb-wym7.pdf).

The public E2 R script reads `data.csv`, keeps `Finished == 1`, applies two attention checks, reCAPTCHA, duplicate and comprehension filters, constructs each two-item score by the arithmetic mean, and analyzes seven repeated conditions. It includes frequency-adjusted ordinary ANOVAs, paired t-tests, Cohen’s d calls, Shapiro/Levene/slope checks, a Friedman omnibus test, Wilcoxon signed-rank checks, and descriptive summaries. See [e2.R](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R), especially the data/exclusion, score-construction, ANCOVA, and pairwise-analysis blocks. This is the publicly visible `main` script, not a verified checkout of the profile's historical commit `2559483e3b7a794abef25861eefcdf769ad9cec9`.

## Original-study coverage matrix

| Direction | Coverage classification | Evidence in reviewed sources | Defensible contribution remaining |
|---|---|---|---|
| AI companion versus other entities | Fully investigated for the core E2 comparison | Preregistration; published article abstract; seven-condition E2 script | Reproduction of estimates is not novel; transparent interval/method robustness only |
| Anticipated mourning | Fully investigated | Primary E2 outcome, two items, paired contrasts and published results | Assess sensitivity of the same estimand; do not claim first discovery |
| Anticipated disappointment | Fully investigated | Secondary preregistered outcome; same script structure | No standalone gap identified |
| Usage frequency | Partially to fully investigated | Preregistered ANCOVA covariate; E2 script fits frequency-adjusted models | Re-estimation with participant dependence handled correctly may be a methods audit, not a new construct result |
| Duration of AI companion use | Partially investigated | E2 script describes Replika months (`months_rep`) and reports descriptive summaries | Original supplement may cover user characteristics; do not claim unstudied without inspecting it |
| Intensity of use | Partially investigated | Hours/day for Replika and hours/week by entity are planned/measured; frequency is in the ANCOVA | A new association could be an extension only after exact prior supplementary coverage is checked |
| Relationship characteristics | Partially investigated | E2 code describes Replika relationship categories; publisher supplement summary says studies 2–3 include user characteristics | Not a demonstrated gap; full supplement needed |
| Subscription characteristics | Partially investigated | E2 code tabulates Replika subscription; earlier working-paper versions discuss subscription/user characteristics | Exact final-article analysis coverage remains unverified |
| Demographic associations | Partially investigated | Age, gender, ethnicity and education summaries in code; supplement summary notes demographic matching | Avoid novelty claim without full supplement review |
| Participant-level bootstrap | Not identified in reviewed E2 script; coverage elsewhere insufficiently evidenced | Script displays paired t/CI and parametric or rank-based checks; no participant bootstrap located | A bootstrap interval can be a methodological extension if clearly labeled and compared with the published method |
| Alternative effect sizes | Partially investigated; implementation concern | `cohen.d(x,y)` is called without `paired=TRUE`; package default is unpaired | Recompute a clearly defined paired effect size only as a documented audit; confirm article's reported metric against full supplement |
| Robustness to analytical decisions | Partially investigated | E2 code has assumption checks, Friedman, Wilcoxon and multiple exclusion steps | A prespecified, auditable robustness matrix may add value; do not imply no robustness analysis exists |
| Missing-data sensitivity | Insufficient evidence | Direct two-item mean makes a composite missing if either item is missing; paired tests use complete pairs; no planned missingness sensitivity found | Document missingness, do not impute or invent alternatives without approval |
| Exclusion-criteria sensitivity | Partially investigated; U.S. criterion unresolved | R code shows completion, attention, reCAPTCHA, duplicate, comprehension and app-name exclusions; no explicit U.S. filter in visible script | Resolve recruitment/preprocessing evidence before interpreting any cohort as preregistered-eligible |

## Related literature (focused)

| Work | Relevance and finding | Limit on use |
|---|---|---|
| De Freitas et al. (2026), [Nature Human Behaviour](https://doi.org/10.1038/s41562-026-02569-3) | Peer-reviewed direct study of anticipated mourning, relationship attachment, product changes and natural experiments. | This project’s source study; cannot itself establish novelty of the same comparison. Full article/supplement should be reviewed through library access. |
| Banks (2024), [“Deletion, departure, death: Experiences of AI companion loss,” *Journal of Social and Personal Relationships* 41(12)](https://doi.org/10.1177/02654075241269688) | Qualitative study of 58 users around the shutdown of Soulmate; establishes context of reported loss and coping. | Different product, event, sample and qualitative questions; not a clinical grief prevalence estimate. |
| De Freitas et al. (2024), [“Chatbots and mental health: insights into the safety of generative AI,” *Journal of Consumer Psychology* 34, 481–491](https://doi.org/10.1002/jcpy.1392) | Review/commentary on risks and relational context. | Not a measurement validation study for the E2 two-item anticipated-mourning score. |
| Skjuve et al. (2021), [“My chatbot companion—a study of human-chatbot relationships,” *International Journal of Human-Computer Studies*](https://doi.org/10.1016/j.ijhcs.2021.102601) | Empirical HCI research on relationship formation with Replika. | Relationship experience is not equivalent to anticipated mourning or clinical grief. |
| Eyal & Cohen (2006), [parasocial breakup study](https://doi.org/10.1207/s15506878jobem5004_5) | Theoretical/empirical comparator for one-sided mediated relationships and separation. | Human-media parasocial ties are not identical to reciprocal-seeming AI interaction. |
| Mikulincer & Shaver (2022), [attachment perspective on loss and grief](https://doi.org/10.1016/j.copsyc.2022.101283) | Theoretical context for attachment and loss. | Does not validate the E2 instrument or establish that anticipated mourning is bereavement. |
| Efron (1979), [bootstrap methods](https://doi.org/10.1214/aos/1176344552); Efron & Tibshirani (1986), [bootstrap accuracy](https://doi.org/10.1214/ss/1177013815); Field & Welsh (2007), [cluster bootstrap](https://doi.org/10.1111/j.1467-9868.2007.00593.x) | Methodological basis for resampling the independent unit and preserving repeated observations within participant. | Bootstrap choice does not remedy selection bias, construct validity, or data-use restrictions. |
| Holm (1979), [sequentially rejective testing](https://doi.org/10.2307/4615733) | Controls family-wise error across a planned comparison family. | Adjustment family and confirmatory status require approval; it is not a substitute for a prespecified estimand. |

Bibliographic records for several of these works are already in `reports/ieee/stage6_bootstrap/references.bib`; the focused metadata audit is also summarized in `docs/AI_LOSS_E2_STAGE7_FINAL_AUDIT.md`. Construct distinctions are mandatory: anticipated mourning for hypothetical loss is not actual bereavement, clinical grief, loneliness, social isolation, or emotional dependence.

## Candidate gaps

| Candidate | Assessment | Classification | Four-page feasibility |
|---|---|---|---|
| A. Bootstrap the six AI-versus-entity mean differences | Core comparisons are already reported with paired tests and intervals. New bootstrap intervals are a useful estimator/uncertainty robustness analysis, not a new substantive discovery. | Reproduction + methodological extension | High if limited to one primary outcome and aggregate reporting |
| B. Use/relationship associations | Frequency is already a planned ANCOVA covariate and the code includes Replika use characteristics. Supplementary analyses may cover more. Confounding and multiplicity are substantial. | Exploratory secondary analysis | Low to moderate; not recommended as primary |
| C. Robustness to estimators, missingness and eligibility | Some estimator and assumption checks already exist. There is a specific unresolved U.S.-eligibility implementation issue and an effect-size implementation question. | Robustness assessment / methods audit | High if focused; requires full source/supplement and release clearance |
| D. Other contribution | No additional distinct gap is established from reviewed evidence. | None established | Do not force one |

## Recommended direction

Conditional recommendation: a **reproducible secondary-analysis and robustness audit of E2’s six paired anticipated-mourning contrasts**, with participant-level bootstrap intervals as an additional uncertainty estimator. The paper should explicitly call this a reproduction/methodological extension. A second, tightly bounded question can examine whether conclusions are stable under the original published scoring/analysis versus a prespecified, participant-preserving alternative, but only after eligibility rules and full supplementary coverage are resolved. Do not make usage associations a primary RQ at this stage.

This recommendation is conditional on rights, privacy, residence eligibility, and instructor approval. If those gates cannot be resolved, use published aggregate results only or seek researcher approval for a different eligible real-world dataset; do not silently substitute one.

## Unresolved source questions

1. Full Nature article and supplementary tables are needed to map repository E2 precisely to final article study labels, sample/exclusion details, intervals, correction family, and all user-characteristic analyses.
2. Public `process.R` content and the exact historical source commit must be compared with the visible `main` script.
3. Determine whether U.S. residency was enforced by recruitment or preprocessing; neither the visible E2 filter block nor local CSV headers verify it.
4. Confirm the original effect-size definition and whether reported Cohen’s d is paired; the visible source call omits `paired=TRUE` while CRAN `effsize` defaults to `FALSE`.
5. Confirm article/data licensing, consent basis, and local institutional determination before any substantive processing.

## Traceable primary sources

- [Publisher article and abstract](https://doi.org/10.1038/s41562-026-02569-3)
- [Publisher supplement description](https://doi.org/10.1038/s41562-026-02569-3)
- [E2 preregistration #199522](https://aspredicted.org/z9pb-wym7.pdf)
- [Original repository README](https://github.com/Ethical-Intelligence-Lab/ai_loss)
- [E2 analysis script](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R)
- [E2 repository directory](https://github.com/Ethical-Intelligence-Lab/ai_loss/tree/main/e2_mourning)
- [CRAN effsize documentation](https://cran.r-project.org/web/packages/effsize/refman/effsize.html)
- [Official R `t.test` documentation](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/t.test.html)
