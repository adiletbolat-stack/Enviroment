"""Wide/long reshaping and paired E2 contrasts; participant is the unit."""
from __future__ import annotations

import pandas as pd

from src.datasets.ai_loss.e2 import CONDITIONS


def wide_to_long(frame: pd.DataFrame, key: str = "participant_key") -> pd.DataFrame:
    if key not in frame or frame[key].isna().any() or frame[key].duplicated().any():
        raise ValueError("Wide table must contain one non-missing internal key per participant")
    required = [f"{outcome}_{condition}" for condition in CONDITIONS for outcome in ("mourn", "disap", "freq")]
    # Frequency is an input field in raw E2 and is renamed to the scored-table convention.
    work = frame.copy()
    for condition in CONDITIONS:
        if f"freq_{condition}" in work and f"freq_{condition}" not in required:
            work[f"freq_{condition}"] = pd.to_numeric(work[f"freq_{condition}"], errors="raise")
    required = [f"{outcome}_{condition}" for condition in CONDITIONS for outcome in ("mourn", "disap")]
    missing = [column for column in required if column not in work]
    if missing:
        raise ValueError("Scored wide table is missing condition outcomes")
    rows = []
    for condition in CONDITIONS:
        row = work[[key, f"mourn_{condition}", f"disap_{condition}"]].copy()
        row["condition"] = condition
        frequency = f"freq_{condition}"
        row["frequency_hours_week"] = work[frequency] if frequency in work else pd.NA
        row = row.rename(columns={f"mourn_{condition}": "mourning", f"disap_{condition}": "disappointment"})
        rows.append(row[[key, "condition", "mourning", "disappointment", "frequency_hours_week"]])
    long = pd.concat(rows, ignore_index=True)
    if long.duplicated([key, "condition"]).any():
        raise ValueError("Duplicate participant-condition pair")
    if len(long) != len(frame) * len(CONDITIONS):
        raise ValueError("Wide-to-long conversion lost condition rows")
    return long


def long_to_wide(long: pd.DataFrame, key: str = "participant_key") -> pd.DataFrame:
    required = {key, "condition", "mourning", "disappointment"}
    if not required.issubset(long.columns):
        raise ValueError("Long table is missing required fields")
    if long.duplicated([key, "condition"]).any():
        raise ValueError("Duplicate participant-condition pair")
    invalid = set(long["condition"].dropna()) - set(CONDITIONS)
    if invalid:
        raise ValueError("Unexpected condition in long table")
    ids = long[key].drop_duplicates()
    full = pd.MultiIndex.from_product([ids, CONDITIONS], names=[key, "condition"])
    indexed = long.set_index([key, "condition"]).reindex(full)
    wide = indexed["mourning"].unstack("condition").rename(columns=lambda c: f"mourn_{c}")
    for outcome in ("disappointment", "frequency_hours_week"):
        if outcome in indexed:
            part = indexed[outcome].unstack("condition")
            prefix = "disap" if outcome == "disappointment" else "freq"
            wide = wide.join(part.rename(columns=lambda c: f"{prefix}_{c}"))
    return wide.reset_index()
