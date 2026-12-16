"""Predefined E2 robustness summaries; caller must enforce the governance gate."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.analysis.paired_inference import friedman_omnibus, paired_contrasts
from src.analysis.bootstrap import participant_bootstrap_ci
from src.datasets.ai_loss.e2 import CONDITIONS


def condition_descriptives(
    scored: pd.DataFrame, outcome: str = "mourn", *, reps: int,
    seed: int, batch_size: int, alpha: float,
) -> dict[str, object]:
    """Aggregate condition summaries with reproducible participant bootstrap CIs."""
    if outcome not in ("mourn", "disap"):
        raise ValueError("outcome must be mourn or disap")
    results = {}
    for offset, condition in enumerate(CONDITIONS):
        field = f"{outcome}_{condition}"
        if field not in scored:
            raise ValueError(f"Condition score missing: {condition}")
        values = pd.to_numeric(scored[field], errors="coerce").to_numpy(dtype=float)
        values = values[np.isfinite(values)]
        n = int(len(values))
        row: dict[str, object] = {"n_valid": n, "n_missing": int(len(scored) - n)}
        if n < 2:
            row.update({"status": "insufficient_observations"})
        else:
            q25, q75 = np.quantile(values, [0.25, 0.75])
            row.update({
                "status": "ok", "mean": float(np.mean(values)), "median": float(np.median(values)),
                "sd": float(np.std(values, ddof=1)), "iqr": float(q75 - q25),
                "minimum": float(np.min(values)), "maximum": float(np.max(values)),
                "bootstrap_percentile_ci95": list(
                    participant_bootstrap_ci(values, reps=reps, seed=seed + offset, batch_size=batch_size, alpha=alpha)
                ),
            })
        results[condition] = row
    return {"outcome": outcome, "conditions": results}


def robustness_sensitivity(
    scored: pd.DataFrame, *, replicate_counts: tuple[int, ...],
    seeds: tuple[int, ...], batch_size: int, alpha: float,
) -> dict[str, object]:
    """Compare bootstrap Monte Carlo settings and complete-block estimates.

    This function does not choose exclusions or alter screening. It assumes its
    input is already an approved scored cohort and is not an authorization gate.
    """
    if not replicate_counts or not seeds or any(value < 2 for value in replicate_counts):
        raise ValueError("Sensitivity requires positive replicate counts and a non-empty seed set")
    runs: dict[str, dict[str, object]] = {}
    for reps in replicate_counts:
        for seed in seeds:
            result = paired_contrasts(scored, outcome="mourn", reps=reps, seed=seed, batch_size=batch_size, alpha=alpha)
            key = f"B{reps}_seed{seed}"
            runs[key] = {
                row["condition"]: {
                    "n_paired": row.get("n_paired"),
                    "mean_difference_ai_minus_condition": row.get("mean_difference_ai_minus_condition"),
                    "bootstrap_percentile_ci95": row.get("bootstrap_percentile_ci95"),
                    "paired_t_ci95": row.get("paired_t_ci95"),
                    "wilcoxon_signed_rank_p": row.get("wilcoxon_signed_rank_p"),
                    "bootstrap_interval_width": (
                        float(row["bootstrap_percentile_ci95"][1] - row["bootstrap_percentile_ci95"][0])
                        if row.get("bootstrap_percentile_ci95") is not None else None
                    ),
                }
                for row in result["results"]
            }
    score_columns = [f"mourn_{condition}" for condition in CONDITIONS]
    if any(column not in scored for column in score_columns):
        raise ValueError("All seven mourning scores are required for complete-block sensitivity")
    complete = scored.dropna(subset=score_columns)
    complete_result = paired_contrasts(
        complete, outcome="mourn", reps=max(replicate_counts), seed=seeds[0], batch_size=batch_size, alpha=alpha,
    )
    complete_rows = {
        row["condition"]: {
            "n_paired": row.get("n_paired"),
            "mean_difference_ai_minus_condition": row.get("mean_difference_ai_minus_condition"),
            "bootstrap_percentile_ci95": row.get("bootstrap_percentile_ci95"),
            "paired_t_ci95": row.get("paired_t_ci95"),
            "wilcoxon_signed_rank_p": row.get("wilcoxon_signed_rank_p"),
            "bootstrap_interval_width": (
                float(row["bootstrap_percentile_ci95"][1] - row["bootstrap_percentile_ci95"][0])
                if row.get("bootstrap_percentile_ci95") is not None else None
            ),
        }
        for row in complete_result["results"]
    }
    return {
        "bootstrap_settings": runs,
        "complete_seven_condition_blocks": {
            "n_complete_blocks": int(len(complete)), "contrasts": complete_rows,
        },
        "friedman_complete_block_omnibus": friedman_omnibus(scored, "mourn"),
        "sample_selection_note": "No alternative screening profile was applied; requires documented justification and approval.",
        "interval_note": "Contrast-specific percentile intervals are marginal, not simultaneous family-wise intervals.",
    }
