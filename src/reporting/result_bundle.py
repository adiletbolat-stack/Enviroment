"""Versioned aggregate result bundle; refuses participant-level objects."""
from __future__ import annotations

import json
import copy
import csv
import hashlib
import numbers
from pathlib import Path
from typing import Any

EMPIRICAL_MIN_CELL_N = 10
FORBIDDEN_KEYS = {"participant_key", "prolific_id", "responseid", "worker_id", "email", "raw_rows", "respondents", "__source_record_index", "source_record_index"}


def _assert_aggregate(value: Any, path: str = "bundle") -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if str(key).lower() in FORBIDDEN_KEYS:
                raise ValueError(f"Forbidden row-level field in result bundle: {path}.{key}")
            _assert_aggregate(item, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            _assert_aggregate(item, f"{path}[{index}]")


def write_result_bundle(bundle: dict[str, Any], path: str | Path) -> Path:
    _assert_aggregate(bundle)
    if bundle.get("execution_mode") not in {"fixture", "benchmark", "sensitivity", "empirical"}:
        raise ValueError("Unknown execution mode")
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(bundle, indent=2, sort_keys=True, allow_nan=False).encode("utf-8")
    destination.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    destination.with_suffix(destination.suffix + ".sha256").write_text(
        f"{digest}  {destination.name}\n", encoding="ascii",
    )
    return destination


def write_aggregate_artifacts(
    bundle: dict[str, Any], output_dir: str | Path,
) -> dict[str, str]:
    """Write the approved aggregate report set and checksums for every file."""
    _assert_aggregate(bundle)
    mode = bundle.get("execution_mode")
    if mode not in {"empirical", "fixture"}:
        raise ValueError("Aggregate artifacts require an empirical or fixture result bundle")
    if mode == "fixture" and "fabricated" not in str(bundle.get("data_status", "")).lower():
        raise ValueError("Fixture artifacts must be explicitly labeled as fabricated synthetic validation")
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    def json_bytes(value: Any) -> bytes:
        return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")

    def csv_bytes(rows: list[dict[str, Any]]) -> bytes:
        fields = list(dict.fromkeys(key for row in rows for key in row))
        from io import StringIO
        stream = StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="raise")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(value, sort_keys=True) if isinstance(value, (dict, list, tuple)) else value for key, value in row.items()})
        return stream.getvalue().encode("utf-8")

    descriptives = bundle.get("condition_descriptives", {}).get("conditions", {})
    paired = bundle.get("paired_mourning", {}).get("results", [])
    reliability = bundle.get("measurement_diagnostics", {}).get("mourning_two_item_reliability", {})
    robustness = bundle.get("robustness", {})
    analysis_metadata = dict(bundle.get("analysis_metadata", {}))
    for key, value in {
        "protocol_version": bundle.get("protocol_version"),
        "protocol_sha256": bundle.get("protocol_sha256"),
        "configuration_checksum": bundle.get("configuration_checksum"),
        "code_version": bundle.get("code_version"),
        "environment": bundle.get("environment"),
        "random_seeds": bundle.get("random_seeds"),
        "dataset_sha256": bundle.get("dataset_provenance", {}).get("dataset_sha256"),
    }.items():
        if value is not None:
            analysis_metadata[key] = value
    bootstrap_rows = []
    for run_name, conditions in robustness.get("bootstrap_settings", {}).items():
        for condition, values in conditions.items():
            bootstrap_rows.append({"setting": run_name, "condition": condition, **values})
    missing_rows = []
    complete = robustness.get("complete_seven_condition_blocks", {})
    missingness_reporting = bundle.get("missingness_reporting", {})
    missingness_status = missingness_reporting.get("status", "not_applicable")
    missingness_interpretation = missingness_reporting.get(
        "interpretation", "Missingness sensitivity was not reported for this execution mode."
    )
    for condition in descriptives:
        paired_row = next((row for row in paired if row.get("condition") == condition), {})
        complete_row = complete.get("contrasts", {}).get(condition, {})
        missing_rows.append({
            "condition": condition,
            "valid_condition_scores": descriptives[condition].get("n_valid"),
            "missing_condition_scores": descriptives[condition].get("n_missing"),
            "contrast_complete_pairs": paired_row.get("n_paired"),
            "complete_seven_condition_blocks": complete.get("n_complete_blocks"),
            "complete_block_contrast_pairs": complete_row.get("n_paired"),
            "comparison_status": missingness_status,
            "interpretation": missingness_interpretation,
        })
    reliability_rows = [{"condition": condition, **values} for condition, values in reliability.items()]
    artifacts: dict[str, bytes] = {
        "dataset_summary.json": json_bytes(bundle.get("dataset_provenance", {})),
        "screening_summary.json": json_bytes(bundle.get("sample_flow", {})),
        "descriptive_statistics.csv": csv_bytes([{"condition": condition, **row} for condition, row in descriptives.items()]),
        "paired_contrasts.csv": csv_bytes(paired),
        "bootstrap_sensitivity.csv": csv_bytes(bootstrap_rows),
        "missingness_sensitivity.csv": csv_bytes(missing_rows),
        "measurement_reliability.csv": csv_bytes(reliability_rows),
        "analysis_metadata.json": json_bytes(analysis_metadata),
    }
    checksums: dict[str, str] = {}
    for name, payload in artifacts.items():
        path = destination / name
        path.write_bytes(payload)
        digest = hashlib.sha256(payload).hexdigest()
        path.with_suffix(path.suffix + ".sha256").write_text(f"{digest}  {name}\n", encoding="ascii")
        checksums[name] = digest
        checksums[path.name + ".sha256"] = hashlib.sha256(path.with_suffix(path.suffix + ".sha256").read_bytes()).hexdigest()
    manifest = destination / "artifact_checksums.json"
    manifest.write_bytes(json_bytes(checksums))
    manifest.with_suffix(manifest.suffix + ".sha256").write_text(
        f"{hashlib.sha256(manifest.read_bytes()).hexdigest()}  {manifest.name}\n", encoding="ascii",
    )
    return {"directory": str(destination), "artifact_count": str(len(artifacts)), "checksum_manifest": str(manifest)}


def apply_empirical_disclosure_control(bundle: dict[str, Any], minimum_n: int = EMPIRICAL_MIN_CELL_N) -> dict[str, Any]:
    """Block small empirical analyses and suppress small aggregate counts.

    This is the repository's existing project-level privacy safeguard; it is
    distinct from external authorization or institutional determination.
    """
    if bundle.get("execution_mode") != "empirical":
        raise ValueError("Disclosure control applies only to empirical bundles")
    if minimum_n < 2:
        raise ValueError("Minimum disclosure cell size must be at least two")
    flow = bundle.get("sample_flow", {})
    if int(flow.get("n_eligible", 0)) < minimum_n:
        raise ValueError("Empirical output blocked: eligible sample is below the disclosure minimum")
    for outcome in ("paired_mourning", "paired_disappointment"):
        if outcome not in bundle:
            continue
        contrasts = bundle.get(outcome, {}).get("results", [])
        if len(contrasts) != 6 or any(int(row.get("n_paired", 0)) < minimum_n for row in contrasts):
            raise ValueError(f"Empirical output blocked: a {outcome} contrast is below the disclosure minimum")
    friedman = bundle.get("friedman_mourning", {})
    if int(friedman.get("n_complete_blocks", 0)) < minimum_n:
        raise ValueError("Empirical output blocked: Friedman complete-block sample is below the disclosure minimum")
    robustness = bundle.get("robustness", {})
    complete_blocks = robustness.get("complete_seven_condition_blocks", {})
    if complete_blocks and int(complete_blocks.get("n_complete_blocks", 0)) < minimum_n:
        raise ValueError("Empirical output blocked: robustness complete-block sample is below the disclosure minimum")
    for setting in robustness.get("bootstrap_settings", {}).values():
        if any(int(row.get("n_paired", 0)) < minimum_n for row in setting.values()):
            raise ValueError("Empirical output blocked: a robustness contrast is below the disclosure minimum")
    condition_rows = bundle.get("condition_descriptives", {}).get("conditions", {})
    if condition_rows and any(int(row.get("n_valid", 0)) < minimum_n for row in condition_rows.values()):
        raise ValueError("Empirical output blocked: a condition summary is below the disclosure minimum")
    output = copy.deepcopy(bundle)

    def suppress(value: Any) -> Any:
        if isinstance(value, dict):
            return {key: suppress(item) for key, item in value.items()}
        if isinstance(value, list):
            return [suppress(item) for item in value]
        if isinstance(value, numbers.Integral) and not isinstance(value, bool) and value < minimum_n:
            return f"<{minimum_n}"
        return value

    for section in ("sample_flow", "measurement_diagnostics", "condition_descriptives", "robustness"):
        if section in output:
            output[section] = suppress(output[section])

    # Cellwise suppression alone is not enough: totals and nested denominators
    # can reveal a suppressed small count by subtraction. Preserve only source
    # and cohort totals in the screening summary, and omit subordinate count
    # fields from the published result bundle.
    flow = output.get("sample_flow", {})
    output["sample_flow"] = {
        key: flow[key] for key in (
            "n_input", "n_eligible", "screening_profile", "cohort_definition",
            "population_eligibility", "ai_companion_eligibility",
            "source_records_are_verified_unique_participants",
        ) if key in flow
    }
    count_keys = {
        "n_valid", "n_missing", "n_paired", "n_complete_blocks",
        "n_complete_item_pairs", "n_excluded", "n_complete_blocks",
    }

    def omit_subordinate_counts(value: Any) -> Any:
        if isinstance(value, dict):
            return {
                key: omit_subordinate_counts(item)
                for key, item in value.items() if key not in count_keys
            }
        if isinstance(value, list):
            return [omit_subordinate_counts(item) for item in value]
        return value

    for section in ("measurement_diagnostics", "condition_descriptives", "paired_mourning", "friedman_mourning", "robustness"):
        if section in output:
            output[section] = omit_subordinate_counts(output[section])
    output["disclosure_control"] = {
        "minimum_cell_n": minimum_n, "suppressed_count_marker": f"<{minimum_n}",
        "status": "project-level technical safeguard; subordinate counts omitted to prevent reconstruction",
    }
    return output


def apply_sensitivity_disclosure_control(bundle: dict[str, Any], minimum_n: int = EMPIRICAL_MIN_CELL_N) -> dict[str, Any]:
    """Block small sensitivity cells and suppress aggregate counts below k."""
    if bundle.get("execution_mode") != "sensitivity":
        raise ValueError("Sensitivity disclosure control applies only to sensitivity bundles")
    _assert_aggregate(bundle)

    def check(value: Any, key: str = "") -> None:
        if isinstance(value, dict):
            for child_key, child in value.items():
                check(child, str(child_key))
        elif isinstance(value, list):
            for child in value:
                check(child, key)
        elif key in {"n_paired", "n_complete_blocks"} and isinstance(value, numbers.Integral) and value < minimum_n:
            raise ValueError("Sensitivity output blocked: a contrast or complete-block cell is below the disclosure minimum")

    check(bundle)
    output = copy.deepcopy(bundle)
    def suppress(value: Any, key: str = "") -> Any:
        if isinstance(value, dict):
            return {name: suppress(item, str(name)) for name, item in value.items()}
        if isinstance(value, list):
            return [suppress(item, key) for item in value]
        if key.startswith("n_") and isinstance(value, numbers.Integral) and not isinstance(value, bool) and value < minimum_n:
            return f"<{minimum_n}"
        return value

    output = suppress(output)
    output["disclosure_control"] = {
        "minimum_cell_n": minimum_n, "suppressed_count_marker": f"<{minimum_n}",
        "status": "project-level technical safeguard; not an external privacy approval",
    }
    return output
