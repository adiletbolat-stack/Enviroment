# Curated empirical evidence

This directory contains publication-safe aggregate outputs from the frozen observable-screening analysis. It contains no source CSV, identifiers, free-text responses, or participant-level scores.

## Contents

- tables/: seven-condition descriptive statistics, six paired contrasts and paired t intervals, reliability summaries, bootstrap sensitivity, and an explicitly qualified missingness-comparison status.
- figures/: three result visualizations in PDF and PNG.
- metadata/analysis_configuration.json: frozen protocol and runtime identifiers without local filesystem paths.
- metadata/aggregate_verification.json: reproducibility checks, aggregate robustness summary, computational equivalence, and sample-selection limitation.
- metadata/aggregate_result_bundle.json: disclosure-controlled aggregate result bundle; the source bundle passed the repository aggregate-key guard and retains the k = 10 setting.
- manifest.json: artifact purposes, formats, SHA-256 checksums, configuration reference, source fingerprint, and disclosure classification.

The disclosure threshold is k = 10. Subordinate sample counts are intentionally omitted from the public missingness table by the disclosure-control step; empty count cells are therefore not estimates of zero. The Stage 5 report states that the seven condition scores were available for all 120 included records, so contrast-specific and complete-block analyses used the same cohort. This provides no alternative missingness-based cohort and does not establish robustness to missing-data mechanisms. That cohort-completeness statement is documented from the prior Stage 5 execution report and was not recomputed in the later remediation session. No intermediate screening cells are included. Aggregate evidence does not grant permission to redistribute the source survey data.

Verify checksums from the repository root with:

~~~powershell
docker run --rm -v "$($PWD.Path):/work" -w /work ai-companion-markers python scripts/verify_evidence.py
~~~
