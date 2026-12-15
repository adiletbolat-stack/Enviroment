"""Two-item E2 mourning and disappointment measurement scoring."""
from __future__ import annotations

import pandas as pd

from src.datasets.ai_loss.e2 import CONDITIONS, ITEM_COLUMNS, OUTCOMES


def score_e2(frame: pd.DataFrame, scale_min: float = 0, scale_max: float = 100) -> pd.DataFrame:
    """Average the published item pairs; a missing item leaves the score missing."""
    missing = [column for column in ITEM_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError("Missing approved E2 item fields")
    out = frame.copy()
    for condition in CONDITIONS:
        for outcome in OUTCOMES:
            pair = [f"{outcome}_{item}_{condition}_1" for item in (1, 2)]
            values = out[pair].apply(pd.to_numeric, errors="raise")
            invalid = values.notna() & ((values < scale_min) | (values > scale_max))
            if invalid.any().any():
                raise ValueError("E2 item value outside configured scale")
            out[f"{outcome}_{condition}"] = values.mean(axis=1, skipna=False)
    return out


def score_diagnostics(scored: pd.DataFrame) -> dict[str, object]:
    """Aggregate-only scoring status; deliberately omits participant rows."""
    return {
        "mourning_scored_n_by_condition": {
            c: int(scored[f"mourn_{c}"].notna().sum()) for c in CONDITIONS
        },
        "disappointment_scored_n_by_condition": {
            c: int(scored[f"disap_{c}"].notna().sum()) for c in CONDITIONS
        },
        "scale": [0, 100],
        "missing_pair_rule": "either item missing => composite missing",
    }
