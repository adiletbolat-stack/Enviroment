"""Privacy-conscious adapter for an authorized, de-identified AI Loss E2 file.

This module never fetches data. It accepts only the small approved analysis
schema; it does not print cell values or participant keys.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd
import numpy as np
from src.datasets.privacy import reject_identifier_columns

CONDITIONS = ("aicomp", "app", "brand", "game", "voice", "pet", "car")
OUTCOMES = ("mourn", "disap")
SCREENING_COLUMNS = (
    "Finished", "att_1", "att_2", "Q_RecaptchaScore",
    "Q_RelevantIDDuplicate", "comp_1", "ai_companion_eligible", "study_population_eligible",
)
ITEM_COLUMNS = tuple(
    f"{outcome}_{item}_{condition}_1"
    for condition in CONDITIONS
    for outcome in OUTCOMES
    for item in (1, 2)
)
FREQUENCY_COLUMNS = tuple(f"freq_{condition}" for condition in CONDITIONS)
APPROVED_COLUMNS = frozenset(("participant_key", *SCREENING_COLUMNS, *ITEM_COLUMNS, *FREQUENCY_COLUMNS))


class E2SchemaError(ValueError):
    """Input did not match the approved, privacy-minimized E2 contract."""


@dataclass(frozen=True)
class E2LoadResult:
    respondents: pd.DataFrame
    audit: dict[str, Any]


def validate_columns(columns: list[str] | tuple[str, ...]) -> None:
    observed = set(columns)
    try:
        reject_identifier_columns(columns)
    except ValueError as exc:
        raise E2SchemaError(str(exc)) from exc
    missing = sorted(APPROVED_COLUMNS - observed)
    unexpected = sorted(observed - APPROVED_COLUMNS)
    if missing or unexpected:
        raise E2SchemaError(
            f"Schema mismatch (missing={missing}; unexpected={unexpected}); "
            "only the approved E2 analysis allowlist is accepted"
        )


def _numeric(df: pd.DataFrame, columns: tuple[str, ...]) -> None:
    for column in columns:
        try:
            df[column] = pd.to_numeric(df[column], errors="raise")
        except (TypeError, ValueError) as exc:
            raise E2SchemaError(f"Non-numeric value in approved field {column!r}") from exc


def _bool_duplicate(series: pd.Series) -> pd.Series:
    normalized = series.astype("string").str.strip().str.lower()
    mapped = normalized.map({"true": True, "false": False, "1": True, "0": False})
    if mapped.isna().any():
        raise E2SchemaError("Duplicate flag contains an unapproved value")
    return mapped.astype(bool)


def prepare_frame(raw: pd.DataFrame, scale_min: float = 0, scale_max: float = 100) -> E2LoadResult:
    """Validate an approved allowlist and apply source-script exclusions.

    The returned participant_key is internal linkage only. Public reports must
    use ``audit`` and aggregate statistics; never serialize this table.
    """
    validate_columns(list(raw.columns))
    df = raw.loc[:, sorted(APPROVED_COLUMNS)].copy()
    if df["participant_key"].isna().any() or df["participant_key"].astype(str).str.strip().eq("").any():
        raise E2SchemaError("Missing internal pseudonymous participant key")
    if df["participant_key"].duplicated().any():
        raise E2SchemaError("Duplicate internal participant key")

    numeric_columns = (
        "Finished", "att_1", "att_2", "Q_RecaptchaScore", "comp_1", "ai_companion_eligible", "study_population_eligible",
        *ITEM_COLUMNS, *FREQUENCY_COLUMNS,
    )
    _numeric(df, numeric_columns)
    required_screening = [column for column in SCREENING_COLUMNS if column != "Q_RelevantIDDuplicate"]
    if df[required_screening].isna().any().any() or df["Q_RelevantIDDuplicate"].isna().any():
        raise E2SchemaError("Screening and custodian eligibility fields must be non-missing")
    for column in numeric_columns:
        values = df[column].dropna().to_numpy(dtype=float)
        if not np.isfinite(values).all():
            raise E2SchemaError(f"Non-finite numeric value in approved field {column!r}")
    for column in ITEM_COLUMNS:
        values = df[column].dropna()
        if ((values < scale_min) | (values > scale_max)).any():
            raise E2SchemaError(f"Response outside configured scale in {column!r}")
    for column in FREQUENCY_COLUMNS:
        values = df[column].dropna()
        if (values < 0).any():
            raise E2SchemaError(f"Negative frequency in {column!r}")
    for column in ("ai_companion_eligible", "study_population_eligible"):
        if not df[column].isin((0, 1)).all():
            raise E2SchemaError(f"Custodian eligibility field {column!r} must contain only 0 or 1")

    dup_flag = _bool_duplicate(df["Q_RelevantIDDuplicate"])
    checks = (
        ("incomplete", df["Finished"].eq(1)),
        ("attention", df["att_1"].eq(2) & df["att_2"].eq(2)),
        ("bot_score", df["Q_RecaptchaScore"].gt(0.5)),
        ("duplicate", ~dup_flag),
        ("comprehension", df["comp_1"].eq(1)),
        ("companion_eligibility", df["ai_companion_eligible"].eq(1)),
        ("study_population", df["study_population_eligible"].eq(1)),
    )
    remaining = pd.Series(True, index=df.index)
    excluded: dict[str, int] = {}
    for name, passed in checks:
        removed = remaining & ~passed.fillna(False)
        excluded[name] = int(removed.sum())
        remaining &= passed.fillna(False)
    selected = df.loc[remaining].copy()

    # The adapter exposes aggregate diagnostics only; no key/value summaries.
    audit = {
        "n_input": int(len(df)),
        "n_eligible": int(len(selected)),
        "n_excluded": int(len(df) - len(selected)),
        "exclusions_sequential": excluded,
        "columns_accepted": int(len(df.columns)),
        "missing_by_condition": {
            condition: {
                outcome: int(selected[[f"{outcome}_{item}_{condition}_1" for item in (1, 2)]].isna().any(axis=1).sum())
                for outcome in OUTCOMES
            }
            for condition in CONDITIONS
        },
    }
    return E2LoadResult(selected, audit)


def load_e2_csv(path: str | Path, scale_min: float = 0, scale_max: float = 100) -> E2LoadResult:
    """Read an explicitly selected local CSV as strings, then validate it."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError("E2 input file does not exist")
    # Inspect only the header first. Reject direct IDs/free text/unreviewed fields
    # before reading any respondent records into memory.
    header = pd.read_csv(file_path, nrows=0, encoding="utf-8")
    validate_columns(list(header.columns))
    raw = pd.read_csv(
        file_path, dtype="string", encoding="utf-8", keep_default_na=True,
        usecols=sorted(APPROVED_COLUMNS),
    )
    return prepare_frame(raw, scale_min=scale_min, scale_max=scale_max)
