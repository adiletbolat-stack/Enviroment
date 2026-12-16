"""Paired contrasts for E2 repeated measures."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
import warnings

from src.analysis.bootstrap import participant_bootstrap_ci
from src.analysis.multiplicity import holm_adjust
from src.datasets.ai_loss.e2 import CONDITIONS


def paired_contrasts(
    scored: pd.DataFrame, outcome: str = "mourn", *, reps: int,
    seed: int, batch_size: int, alpha: float,
) -> dict[str, object]:
    if outcome not in ("mourn", "disap"):
        raise ValueError("outcome must be mourn or disap")
    reference = f"{outcome}_aicomp"
    if reference not in scored:
        raise ValueError("AI companion reference score missing")
    rows: list[dict[str, object]] = []
    for condition in CONDITIONS:
        if condition == "aicomp":
            continue
        target = f"{outcome}_{condition}"
        if target not in scored:
            raise ValueError(f"Condition score missing: {condition}")
        pair = scored[[reference, target]].apply(pd.to_numeric, errors="coerce").dropna()
        pair = pair[np.isfinite(pair.to_numpy(dtype=float)).all(axis=1)]
        differences = (pair[reference] - pair[target]).to_numpy(dtype=float)
        n = int(len(differences))
        if n < 2:
            rows.append({"condition": condition, "n_paired": n, "status": "insufficient_pairs"})
            continue
        mean_difference = float(np.mean(differences))
        sd_difference = float(np.std(differences, ddof=1))
        t_result = stats.ttest_1samp(differences, popmean=0.0) if sd_difference else None
        all_zero = bool(np.all(differences == 0))
        t_ci = stats.t.interval(1 - alpha, df=n - 1, loc=mean_difference, scale=stats.sem(differences)) if sd_difference else None
        if np.all(differences == 0):
            wilcoxon_p = 1.0
            wilcoxon_method = "not_applicable_all_zero"
            wilcoxon_warning = None
        else:
            nonzero_abs = np.abs(differences[differences != 0])
            has_zero_or_ties = len(nonzero_abs) != len(differences) or len(np.unique(nonzero_abs)) != len(nonzero_abs)
            wilcoxon_method = "approx" if has_zero_or_ties or n > 50 else "exact"
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always", UserWarning)
                wilcoxon_p = float(stats.wilcoxon(differences, alternative="two-sided", zero_method="wilcox", correction=False, method=wilcoxon_method).pvalue)
            wilcoxon_warning = "; ".join(sorted({str(w.message) for w in caught})) or None
        rows.append({
            "condition": condition, "n_paired": n, "status": "ok",
            "mean_difference_ai_minus_condition": mean_difference,
            "median_difference": float(np.median(differences)),
            "sd_paired_difference": sd_difference,
            "paired_t_se": sd_difference / np.sqrt(n),
            "cohen_dz": mean_difference / sd_difference if sd_difference else None,
            "paired_t_df": n - 1,
            # A zero-variance t statistic and its t interval are undefined.
            # The conventional p=1 for the all-zero vector is explicit below;
            # do not disguise undefined statistics as zero estimates.
            "paired_t": float(t_result.statistic) if t_result is not None and np.isfinite(t_result.statistic) else None,
            "paired_t_p": float(t_result.pvalue) if t_result is not None and np.isfinite(t_result.pvalue) else None,
            "paired_t_status": "all_zero_differences; t, p, and CI undefined; Holm placeholder only" if all_zero else ("ok" if t_result is not None else "constant_nonzero_differences; t, p, and CI undefined"),
            "paired_t_ci95": [float(t_ci[0]), float(t_ci[1])] if t_ci is not None else None,
            "wilcoxon_signed_rank_p": wilcoxon_p,
            "wilcoxon_method": wilcoxon_method,
            "wilcoxon_warning": wilcoxon_warning,
            "bootstrap_percentile_ci95": list(participant_bootstrap_ci(
                differences, reps=reps, seed=seed, batch_size=batch_size, alpha=alpha,
            )),
        })
    primary_family = [row for row in rows]
    # Preserve the prespecified six-test family when an individual contrast is
    # unestimable: its p placeholder is 1 only for multiplicity adjustment and
    # the contrast remains visibly unestimable in the result rows.
    adjusted = holm_adjust([float(row["paired_t_p"]) if row.get("paired_t_p") is not None else 1.0 for row in primary_family], alpha=alpha)
    for row, p_adj, reject in zip(primary_family, adjusted["adjusted_p"], adjusted["reject"]):
        if row.get("status") == "ok" and row.get("paired_t_p") is not None:
            row["holm_adjusted_p"] = p_adj
            row["holm_reject"] = reject
        else:
            row["holm_adjusted_p"] = None
            row["holm_reject"] = None
    return {"outcome": outcome, "reference": "aicomp", "family": "six prespecified AI-companion vs non-AI contrasts; p=1 placeholder used only for unestimable members", "multiplicity": adjusted, "results": rows}


def friedman_omnibus(scored: pd.DataFrame, outcome: str = "mourn") -> dict[str, object]:
    """Complete-block Friedman sensitivity test across the seven entity levels."""
    if outcome not in ("mourn", "disap"):
        raise ValueError("outcome must be mourn or disap")
    columns = [f"{outcome}_{condition}" for condition in CONDITIONS]
    if any(column not in scored for column in columns):
        raise ValueError("All seven condition scores are required")
    blocks = scored[columns].apply(pd.to_numeric, errors="coerce").dropna()
    n = len(blocks)
    if n < 2:
        return {"outcome": outcome, "n_complete_blocks": int(n), "status": "insufficient_complete_blocks"}
    values = blocks.to_numpy(dtype=float)
    if np.all(values == values[:, [0]]):
        return {"outcome": outcome, "n_complete_blocks": int(n), "status": "all_tied_blocks; p=1 convention", "chi_square": 0.0, "df": len(CONDITIONS) - 1, "p_value": 1.0, "test": "Friedman complete-block omnibus"}
    result = stats.friedmanchisquare(*(blocks[column].to_numpy() for column in columns))
    if not np.isfinite(result.statistic) or not np.isfinite(result.pvalue):
        return {"outcome": outcome, "n_complete_blocks": int(n), "status": "undefined_degenerate_ranks", "chi_square": None, "df": len(CONDITIONS) - 1, "p_value": None, "test": "Friedman complete-block omnibus"}
    return {"outcome": outcome, "n_complete_blocks": int(n), "status": "ok", "chi_square": float(result.statistic), "df": len(CONDITIONS) - 1, "p_value": float(result.pvalue), "test": "Friedman complete-block omnibus"}
