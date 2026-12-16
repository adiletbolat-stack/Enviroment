"""Two-item E2 anticipated-mourning score and aggregate diagnostics."""
from __future__ import annotations

import pandas as pd
import numpy as np
from scipy import stats

from src.datasets.ai_loss.e2 import CONDITIONS, ITEM_COLUMNS, validate_columns


def score_e2(frame: pd.DataFrame, scale_min: float = 0, scale_max: float = 100) -> pd.DataFrame:
    """Average the published item pairs; a missing item leaves the score missing."""
    validate_columns(list(frame.columns))
    missing = [column for column in ITEM_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError("Missing approved E2 item fields")
    out = frame.copy()
    for condition in CONDITIONS:
        pair = [f"mourn_{item}_{condition}_1" for item in (1, 2)]
        values = out[pair].apply(pd.to_numeric, errors="raise")
        invalid = values.notna() & ((values < scale_min) | (values > scale_max))
        if invalid.any().any():
            raise ValueError("E2 item value outside configured scale")
        out[f"mourn_{condition}"] = values.mean(axis=1, skipna=False)
    return out


def score_diagnostics(scored: pd.DataFrame) -> dict[str, object]:
    """Aggregate-only scoring status; deliberately omits participant rows."""
    reliability = {}
    for condition in CONDITIONS:
        first = pd.to_numeric(scored[f"mourn_1_{condition}_1"], errors="coerce")
        second = pd.to_numeric(scored[f"mourn_2_{condition}_1"], errors="coerce")
        pair = pd.concat([first, second], axis=1).dropna().to_numpy(dtype=float)
        if len(pair) < 2:
            correlation, spearman_brown, status = None, None, "insufficient_pairs"
        elif np.std(pair[:, 0], ddof=1) == 0 or np.std(pair[:, 1], ddof=1) == 0:
            correlation, spearman_brown, status = None, None, "constant_item"
        else:
            correlation = float(stats.pearsonr(pair[:, 0], pair[:, 1]).statistic)
            spearman_brown = (2 * correlation / (1 + correlation)) if correlation != -1 else None
            if not np.isfinite(correlation) or (spearman_brown is not None and not np.isfinite(spearman_brown)):
                correlation, spearman_brown, status = None, None, "undefined"
            elif spearman_brown is None:
                status = "undefined_spearman_brown"
            else:
                spearman_brown, status = float(spearman_brown), "ok"
        reliability[condition] = {
            "n_complete_item_pairs": int(len(pair)), "inter_item_pearson_r": correlation,
            "spearman_brown": spearman_brown, "status": status,
        }
    return {
        "mourning_scored_n_by_condition": {
            c: int(scored[f"mourn_{c}"].notna().sum()) for c in CONDITIONS
        },
        "scale": [0, 100],
        "missing_pair_rule": "either item missing => composite missing",
        "mourning_two_item_reliability": reliability,
        "reliability_note": "descriptive internal consistency; not evidence of construct validity",
    }
