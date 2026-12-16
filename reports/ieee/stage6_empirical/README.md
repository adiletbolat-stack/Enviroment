# Empirical IEEE paper

**Anticipated Mourning of AI Companion Loss: A Bootstrap-Based Secondary Analysis**

This IEEE conference paper reports a secondary quantitative analysis of the supplied AI Loss E2 survey observations. The observable screening profile yielded 120 screened records; the file does not establish unique participants or eligibility for the original study population. The primary estimand is the within-record mean anticipated-mourning difference between the AI companion and each of six comparison conditions.

## Files

- [Final four-page PDF](main.pdf)
- [LaTeX source](main.tex) and modular text in `sections/`
- [BibTeX bibliography](references.bib)
- Vector architecture diagram and empirical figures in `figures/`
- [Overleaf-ready source archive](../stage6_empirical_overleaf.zip)

## Main results

In the 120-record observable cohort, the AI-companion mean (64.03/100) exceeded the five nonliving comparison means by 9.36–17.47 points and was 10.77 points below the pet mean. All six paired percentile-bootstrap 95% intervals excluded zero; paired t tests remained significant after Holm correction. Across 54 bootstrap resampling configurations, all contrast directions were unchanged and all intervals excluded zero. Paired t and Wilcoxon checks agreed in direction. Strict verified-eligibility sensitivity was unavailable.

The paired t confidence interval is the conventional reference baseline for the same mean paired-difference estimand. The paper does not claim that either interval method is universally more accurate. The sequential implementation is computational validation of the primary bounded-batch vectorized bootstrap, not a separate behavioral comparator.

## Build

The project uses the repository's IEEE LaTeX Docker image. From the repository root:

```powershell
docker run --rm --mount "type=bind,source=${PWD},target=/workspace" `
  --workdir /workspace/reports/ieee/stage6_empirical `
  enviroment-ieee-latex:bookworm-2026-12 `
  latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error `
  -outdir=/workspace/reports/ieee/stage6_empirical_build/current main.tex
```

To edit in Overleaf, upload `stage6_empirical_overleaf.zip` and compile `main.tex` with pdfLaTeX/BibTeX. The archive contains only the manuscript, bibliography, and required figures; it excludes the source CSV, respondent-level records, credentials, and local build output.

The empirical analysis used the frozen Stage 4–5 pipeline and Docker environment recorded in the project reports. Its aggregate evidence includes SHA-256 checksums, repeat-run comparison, and 99 passing automated tests. This paper directory does not contain respondent records. The current research branch is not represented as a public release.

## Limitations

Results describe the observable screened records and hypothetical anticipated mourning. Participant uniqueness, exact upstream file provenance, source license/reuse terms, consent compatibility, privacy basis, original eligibility and residency, and institutional ethics status remain unverified or unresolved. Course-instructor suitability confirmation is researcher-reported and is not formal ethics approval or data-use authorization. Findings do not establish causality, clinical grief, actual bereavement, or population-wide generalizability.
