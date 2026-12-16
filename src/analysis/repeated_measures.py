"""Wide/long reshaping and paired E2 contrasts; participant is the unit."""
from __future__ import annotations

import pandas as pd

from src.datasets.ai_loss.e2 import CONDITIONS, INTERNAL_ROW_INDEX


def _linkage_column(frame: pd.DataFrame, key: str | None, *, unique_rows: bool) -> str:
    if key is not None:
        selected = key
    elif "participant_key" in frame:
        selected = "participant_key"
    else:
        selected = INTERNAL_ROW_INDEX
    if selected not in frame or frame[selected].isna().any() or (unique_rows and frame[selected].duplicated().any()):
        raise ValueError("Table must contain a non-missing internal row-linkage field")
    return selected


def wide_to_long(frame: pd.DataFrame, key: str | None = None) -> pd.DataFrame:
    key = _linkage_column(frame, key, unique_rows=True)
    work = frame.copy()
    required = [f"mourn_{condition}" for condition in CONDITIONS]
    missing = [column for column in required if column not in work]
    if missing:
        raise ValueError("Scored wide table is missing condition outcomes")
    rows = []
    for condition in CONDITIONS:
        columns = [key, f"mourn_{condition}"]
        if f"disap_{condition}" in work:
            columns.append(f"disap_{condition}")
        row = work[columns].copy()
        row["condition"] = condition
        frequency = f"freq_{condition}"
        if frequency in work:
            row["frequency_hours_week"] = pd.to_numeric(work[frequency], errors="raise")
        rename = {f"mourn_{condition}": "mourning"}
        if f"disap_{condition}" in work:
            rename[f"disap_{condition}"] = "disappointment"
        rows.append(row.rename(columns=rename))
    long = pd.concat(rows, ignore_index=True)
    if long.duplicated([key, "condition"]).any():
        raise ValueError("Duplicate participant-condition pair")
    if len(long) != len(frame) * len(CONDITIONS):
        raise ValueError("Wide-to-long conversion lost condition rows")
    return long


def long_to_wide(long: pd.DataFrame, key: str | None = None) -> pd.DataFrame:
    key = _linkage_column(long, key, unique_rows=False)
    required = {key, "condition", "mourning"}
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
