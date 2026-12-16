"""Privacy-conscious adapter for an authorized, de-identified AI Loss E2 file.

This module never fetches data. It accepts only the small approved analysis
schema; it does not print cell values or participant keys.
"""
from __future__ import annotations

from dataclasses import dataclass
import csv
import hashlib
from pathlib import Path
from typing import Any

import pandas as pd
import numpy as np
from src.datasets.privacy import reject_identifier_columns

CONDITIONS = ("aicomp", "app", "brand", "game", "voice", "pet", "car")
SOURCE_SCREENING_COLUMNS = (
    "Finished", "att_1", "att_2", "Q_RecaptchaScore",
    "Q_RelevantIDDuplicate", "comp_1",
)
VERIFIED_ELIGIBILITY_COLUMNS = ("ai_companion_eligible", "study_population_eligible")
LINKAGE_KEY_COLUMN = "participant_key"
INTERNAL_ROW_INDEX = "__source_record_index"
SCREENING_COLUMNS = (*SOURCE_SCREENING_COLUMNS, *VERIFIED_ELIGIBILITY_COLUMNS)
ITEM_COLUMNS = tuple(f"mourn_{item}_{condition}_1" for condition in CONDITIONS for item in (1, 2))
OBSERVABLE_COLUMNS = frozenset((*SOURCE_SCREENING_COLUMNS, *ITEM_COLUMNS))
VERIFIED_COLUMNS = frozenset((LINKAGE_KEY_COLUMN, *SCREENING_COLUMNS, *ITEM_COLUMNS))
OPTIONAL_SOURCE_COLUMNS = VERIFIED_COLUMNS - OBSERVABLE_COLUMNS
# Backward-compatible name for the stricter, custodian-reviewed contract.
APPROVED_COLUMNS = VERIFIED_COLUMNS
OBSERVABLE_PROFILE = "observable_screening"
VERIFIED_PROFILE = "verified_original_eligibility"


class E2SchemaError(ValueError):
    """Input did not match the approved, privacy-minimized E2 contract."""


@dataclass(frozen=True)
class E2LoadResult:
    respondents: pd.DataFrame
    audit: dict[str, Any]


@dataclass(frozen=True)
class E2FileInspection:
    """Schema/provenance-only inspection; never materializes row values."""
    path: str
    sha256: str
    n_rows: int
    n_columns: int
    required_columns_present: int
    missing_required_columns: tuple[str, ...]
    extra_source_columns: int
    duplicate_headers: tuple[str, ...]
    encoding_valid: bool
    schema_compatible: bool
    observable_screening_compatible: bool
    verified_original_eligibility_compatible: bool


def inspect_e2_csv(path: str | Path) -> E2FileInspection:
    """Read headers and count records without creating a participant DataFrame.

    Only aggregate schema facts and a digest are returned. Header names outside
    the reviewed contract are counted, never emitted.
    """
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError("E2 input file does not exist")
    digest = hashlib.sha256()
    with file_path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    try:
        with file_path.open("r", encoding="utf-8", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            headers = next(reader)
            n_rows = sum(1 for _ in reader)
    except UnicodeDecodeError as exc:
        raise E2SchemaError("Input is not valid UTF-8") from exc
    except (csv.Error, StopIteration) as exc:
        raise E2SchemaError("Input is not a valid CSV with a header row") from exc
    duplicates = tuple(sorted({name for name in headers if headers.count(name) > 1}))
    header_set = set(headers)
    missing = tuple(sorted(OBSERVABLE_COLUMNS - header_set))
    extras = len(header_set - VERIFIED_COLUMNS)
    observable_compatible = not duplicates and not missing
    verified_compatible = not duplicates and VERIFIED_COLUMNS.issubset(header_set)
    return E2FileInspection(
        path=str(file_path), sha256=digest.hexdigest(), n_rows=n_rows,
        n_columns=len(headers), required_columns_present=len(OBSERVABLE_COLUMNS) - len(missing),
        missing_required_columns=missing, extra_source_columns=extras,
        duplicate_headers=duplicates, encoding_valid=True,
        schema_compatible=observable_compatible,
        observable_screening_compatible=observable_compatible,
        verified_original_eligibility_compatible=verified_compatible,
    )


def _resolve_profile(columns: set[str], profile: str) -> str:
    if profile == "auto":
        if VERIFIED_COLUMNS.issubset(columns):
            return VERIFIED_PROFILE
        if OBSERVABLE_COLUMNS.issubset(columns):
            return OBSERVABLE_PROFILE
        raise E2SchemaError("Source does not satisfy either reviewed E2 input schema")
    if profile not in (OBSERVABLE_PROFILE, VERIFIED_PROFILE):
        raise E2SchemaError("Unknown E2 screening profile")
    required = VERIFIED_COLUMNS if profile == VERIFIED_PROFILE else OBSERVABLE_COLUMNS
    if not required.issubset(columns):
        raise E2SchemaError(f"Source is missing required fields for profile {profile!r}")
    return profile


def validate_columns(columns: list[str] | tuple[str, ...], profile: str = "auto") -> None:
    """Validate an in-memory source table against one of the two input schemas."""
    if len(columns) != len(set(columns)):
        raise E2SchemaError("Duplicate column names in analytical input")
    observed = set(columns)
    try:
        reject_identifier_columns(columns)
    except ValueError as exc:
        raise E2SchemaError(str(exc)) from exc
    selected_profile = _resolve_profile(observed, profile)
    required = VERIFIED_COLUMNS if selected_profile == VERIFIED_PROFILE else OBSERVABLE_COLUMNS
    allowed = VERIFIED_COLUMNS | {INTERNAL_ROW_INDEX}
    missing = sorted(required - observed)
    unexpected = sorted(observed - allowed)
    if missing or unexpected:
        raise E2SchemaError(
            f"Schema mismatch (missing={missing}; unexpected={unexpected}); only reviewed E2 fields are accepted"
        )
    if selected_profile == OBSERVABLE_PROFILE and LINKAGE_KEY_COLUMN in observed:
        # Do not ingest a source identifier merely because it happens to exist.
        raise E2SchemaError("Observable-screening input must not contain participant identifiers")


def validate_file_columns(columns: list[str] | tuple[str, ...], profile: str = "auto") -> str:
    """Validate source headers and return the selected, explicit schema profile."""
    duplicates = sorted({name for name in columns if columns.count(name) > 1})
    if duplicates:
        raise E2SchemaError("CSV contains duplicate column headers")
    return _resolve_profile(set(columns), profile)


def _numeric(df: pd.DataFrame, columns: tuple[str, ...]) -> None:
    for column in columns:
        try:
            df[column] = pd.to_numeric(df[column], errors="raise")
        except (TypeError, ValueError) as exc:
            raise E2SchemaError(f"Non-numeric value in approved field {column!r}") from exc


def _screening_configuration(profile_name: str) -> tuple[str, dict[str, Any]]:
    """Load the versioned screening profile; do not duplicate cutoffs in code."""
    import yaml
    profile_path = Path(__file__).resolve().parents[3] / "configs" / "profiles" / "ai_loss_e2.yaml"
    try:
        profile = yaml.safe_load(profile_path.read_text(encoding="utf-8"))["profile"]
        rules = profile["screening_profiles"][profile_name]
        missing_policy = profile["sample_selection"]["missing_or_unknown_screening_values"]
    except (OSError, KeyError, TypeError, yaml.YAMLError):
        raise E2SchemaError("The versioned E2 screening configuration is invalid") from None
    expected = {"finished", "attention", "recaptcha_score", "duplicate", "comprehension"}
    if profile_name == VERIFIED_PROFILE:
        expected |= {"companion_eligibility", "study_population_eligibility"}
    if set(rules) != expected:
        raise E2SchemaError("The versioned E2 screening configuration has an unexpected rule set")
    if missing_policy != "fail_rule_conservatively":
        raise E2SchemaError("The versioned E2 screening missing-value policy is not approved")
    referenced = {rules["finished"]["field"], *rules["attention"]["fields"], rules["recaptcha_score"]["field"],
                  rules["duplicate"]["field"], rules["comprehension"]["field"],
                  *([rules["companion_eligibility"]["field"], rules["study_population_eligibility"]["field"]]
                    if profile_name == VERIFIED_PROFILE else [])}
    expected_fields = set(SOURCE_SCREENING_COLUMNS)
    if profile_name == VERIFIED_PROFILE:
        expected_fields.update(VERIFIED_ELIGIBILITY_COLUMNS)
    if referenced != expected_fields:
        raise E2SchemaError("The screening profile fields do not match the reviewed schema")
    return profile_name, rules


def prepare_frame(
    raw: pd.DataFrame, scale_min: float = 0, scale_max: float = 100, *, profile: str = "auto",
) -> E2LoadResult:
    """Validate and screen an approved input schema without inventing eligibility.

    Observable rows receive an internal source-order index solely to preserve
    within-row condition pairing. It does not establish participant uniqueness.
    """
    selected_profile = _resolve_profile(set(raw.columns), profile)
    validate_columns(list(raw.columns), selected_profile)
    required_columns = VERIFIED_COLUMNS if selected_profile == VERIFIED_PROFILE else OBSERVABLE_COLUMNS
    df = raw.loc[:, sorted(required_columns)].copy()
    if selected_profile == VERIFIED_PROFILE:
        if df[LINKAGE_KEY_COLUMN].isna().any() or df[LINKAGE_KEY_COLUMN].astype(str).str.strip().eq("").any():
            raise E2SchemaError("Missing internal pseudonymous participant key")
        if df[LINKAGE_KEY_COLUMN].duplicated().any():
            raise E2SchemaError("Duplicate internal pseudonymous participant key")
    else:
        df[INTERNAL_ROW_INDEX] = np.arange(len(df), dtype=np.int64)

    screening_numeric_columns = (*SOURCE_SCREENING_COLUMNS[:4], "comp_1")
    if selected_profile == VERIFIED_PROFILE:
        screening_numeric_columns += VERIFIED_ELIGIBILITY_COLUMNS
    invalid_screening_values: dict[str, int] = {}
    for column in screening_numeric_columns:
        parsed = pd.to_numeric(df[column], errors="coerce")
        invalid_screening_values[column] = int((df[column].notna() & parsed.isna()).sum())
        df[column] = parsed
    for column in screening_numeric_columns:
        values = df[column].dropna().to_numpy(dtype=float)
        if not np.isfinite(values).all():
            # A malformed screening value is unknown and therefore fails that
            # screening predicate below; it is never interpreted as a pass.
            df.loc[~np.isfinite(pd.to_numeric(df[column], errors="coerce")), column] = np.nan
    if selected_profile == VERIFIED_PROFILE:
        for column in VERIFIED_ELIGIBILITY_COLUMNS:
            observed = df[column].dropna()
            if not observed.isin((0, 1)).all():
                raise E2SchemaError(f"Custodian eligibility field {column!r} must contain only 0 or 1")

    screening_profile, rules = _screening_configuration(selected_profile)
    # Missing/unknown screening values conservatively fail the relevant rule;
    # aggregate quality counts below record their occurrence.
    duplicate_field = rules["duplicate"]["field"]
    duplicate_text = df[duplicate_field].astype("string")
    # The source R script uses read.csv() and excludes only the exact lowercase
    # string "true". In this character column, empty CSV fields remain "" in R
    # (they are not converted to NA); preserve that distinction in Python.
    # Explicit "false" is also an observed-compatible nonduplicate encoding.
    # Other tokens and true NA values remain unknown and fail conservatively.
    duplicate_status = duplicate_text.map({"true": "duplicate", "false": "nonduplicate", "": "nonduplicate"})
    duplicate_unknown = duplicate_status.isna()
    checks: list[tuple[str, pd.Series]] = [
        ("incomplete", df[rules["finished"]["field"]].eq(rules["finished"]["equals"])),
        ("attention", df[rules["attention"]["fields"][0]].eq(rules["attention"]["equals"]) & df[rules["attention"]["fields"][1]].eq(rules["attention"]["equals"])),
        ("bot_score", df[rules["recaptcha_score"]["field"]].gt(rules["recaptcha_score"]["greater_than"])),
        ("duplicate", duplicate_status.eq("nonduplicate") if rules["duplicate"]["exclude_true"] else pd.Series(True, index=df.index)),
        ("comprehension", df[rules["comprehension"]["field"]].eq(rules["comprehension"]["equals"])),
    ]
    if selected_profile == VERIFIED_PROFILE:
        checks.extend([
            ("companion_eligibility", df[rules["companion_eligibility"]["field"]].eq(rules["companion_eligibility"]["equals"])),
            ("study_population", df[rules["study_population_eligibility"]["field"]].eq(rules["study_population_eligibility"]["equals"])),
        ])
    remaining = pd.Series(True, index=df.index)
    excluded: dict[str, int] = {}
    overlapping_failures: dict[str, int] = {}
    for name, passed in checks:
        failed = ~passed.fillna(False)
        removed = remaining & failed
        excluded[name] = int(removed.sum())
        overlapping_failures[name] = int(failed.sum())
        remaining &= passed.fillna(False)
    selected = df.loc[remaining].copy()

    # Outcomes are validated only for the screened analytical cohort. Invalid
    # outcome values in records already excluded by a frozen screening rule do
    # not affect an estimate; malformed values among included records fail fast.
    _numeric(selected, ITEM_COLUMNS)
    for column in ITEM_COLUMNS:
        values = selected[column].dropna().to_numpy(dtype=float)
        if not np.isfinite(values).all():
            raise E2SchemaError(f"Non-finite numeric value in approved field {column!r}")
        if ((values < scale_min) | (values > scale_max)).any():
            raise E2SchemaError(f"Response outside configured scale in {column!r}")

    # The adapter exposes aggregate diagnostics only; no key/value summaries.
    audit = {
        "n_input": int(len(df)),
        "n_eligible": int(len(selected)),
        "n_excluded": int(len(df) - len(selected)),
        "exclusions_sequential": excluded,
        "failures_overlapping": overlapping_failures,
        "unknown_or_missing_duplicate_flags": int(duplicate_unknown.sum()),
        "missing_screening_values": {column: int(df[column].isna().sum()) for column in SOURCE_SCREENING_COLUMNS},
        "malformed_screening_values": invalid_screening_values,
        "columns_accepted": int(len(df.columns)),
        "screening_profile": screening_profile,
        "cohort_definition": (
            "verified original eligibility; custodian-reviewed key and eligibility flags present"
            if selected_profile == VERIFIED_PROFILE else
            "observable screening cohort; source record is not verified as a unique participant; consent, residence, and AI-companion eligibility unresolved"
        ),
        "population_eligibility": "verified_by_custodian" if selected_profile == VERIFIED_PROFILE else "unavailable_unresolved",
        "ai_companion_eligibility": "verified_by_custodian" if selected_profile == VERIFIED_PROFILE else "unavailable_unresolved",
        "source_records_are_verified_unique_participants": selected_profile == VERIFIED_PROFILE,
        "missing_by_condition": {
            condition: int(selected[[f"mourn_{item}_{condition}_1" for item in (1, 2)]].isna().any(axis=1).sum())
            for condition in CONDITIONS
        },
    }
    return E2LoadResult(selected, audit)


def load_e2_csv(
    path: str | Path, scale_min: float = 0, scale_max: float = 100, *, profile: str = "auto",
) -> E2LoadResult:
    """Selectively read only a reviewed E2 allowlist; all source extras stay unloaded."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError("E2 input file does not exist")
    # Inspect the header first, then ask pandas to materialize only the primary
    # outcome allowlist. All source-only and secondary columns stay unloaded.
    try:
        with file_path.open("r", encoding="utf-8", newline="") as stream:
            headers = next(csv.reader(stream, strict=True))
    except UnicodeDecodeError as exc:
        raise E2SchemaError("Input is not valid UTF-8") from exc
    except (csv.Error, StopIteration) as exc:
        raise E2SchemaError("Input is not a valid CSV with a header row") from exc
    selected_profile = validate_file_columns(headers, profile)
    allowlist = VERIFIED_COLUMNS if selected_profile == VERIFIED_PROFILE else OBSERVABLE_COLUMNS
    try:
        raw = pd.read_csv(
            file_path, dtype="string", encoding="utf-8", keep_default_na=True,
            usecols=sorted(allowlist),
        )
        # pandas' default NA table collapses an empty character-valued
        # duplicate flag into NA. R's original read.csv pipeline retains it as
        # an empty string, so reload this single allowlisted screening column
        # with NA conversion disabled and restore its source-faithful values.
        duplicate_raw = pd.read_csv(
            file_path, dtype="string", encoding="utf-8", keep_default_na=False,
            usecols=["Q_RelevantIDDuplicate"],
        )
    except (pd.errors.ParserError, UnicodeDecodeError):
        raise E2SchemaError("CSV row structure or encoding is invalid") from None
    if len(duplicate_raw) != len(raw):
        raise E2SchemaError("CSV row structure differs between allowlisted reads")
    raw["Q_RelevantIDDuplicate"] = duplicate_raw["Q_RelevantIDDuplicate"].to_numpy()
    # Defensive assertion: sensitive and all other unapproved source columns
    # must never appear in the analytical DataFrame.
    validate_columns(list(raw.columns), selected_profile)
    return prepare_frame(raw, scale_min=scale_min, scale_max=scale_max, profile=selected_profile)
