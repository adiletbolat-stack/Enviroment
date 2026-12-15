# AI Loss E2 Architecture

The E2 profile is isolated from the legacy text-marker workflow and Task 3 benchmark.

```text
explicit local CSV + human governance manifest
                  │
                  ▼
        provenance fail-closed gate
                  │
          strict schema/privacy gate
                  │
     sequential eligibility accounting
                  │
      two-item score construction
                  │
       wide ↔ repeated-measures long
          ┌───────┴────────┐
          ▼                ▼
 paired contrasts      source ANCOVA port
 participant bootstrap  clustered hours model
 Holm / Friedman        exploratory only
          └───────┬────────┘
                  ▼
 aggregate-only versioned result bundle
```

## Module boundaries

- `src/datasets/ai_loss/e2.py`: explicit field allowlist, typing, source-compatible screening flow, aggregate audit.
- `src/datasets/privacy.py`: identifier-like column rejection; the exact allowlist remains the primary control.
- `src/datasets/provenance.py`: hash verification and evidence consistency for empirical mode.
- `src/measurements/ai_loss_e2.py`: two-item composites, source scale validation, missing-pair semantics.
- `src/analysis/repeated_measures.py`: participant-preserving wide/long representation.
- `src/analysis/paired_inference.py`: six paired contrasts and complete-block Friedman test.
- `src/analysis/bootstrap.py`: sequential and bounded-batch vectorized participant bootstrap implementations.
- `src/analysis/multiplicity.py`: Holm adjustment.
- `src/analysis/reference_method.py`: source formula port and exploratory person-mean/within-person frequency model.
- `src/analysis/ordinal_sensitivity.py`: capability decision; no independent-row ordinal model is mislabelled as mixed.
- `src/reporting/`: aggregate result bundle and fixture-watermarked figures.
- `src/ai_loss_e2_cli.py`: explicit fixture, benchmark, and governance-gated empirical modes.

The historical `src/metrics.py`, `src/stats.py`, `src/make_paper_artifacts.py`, synthetic data, and Task 3 benchmark remain separate. The empirical profile imports none of the marker-rate routines. The paper artifact generator is not connected to fixture output, preventing fixture-to-paper contamination.
