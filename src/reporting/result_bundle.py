"""Versioned aggregate result bundle; refuses participant-level objects."""
from __future__ import annotations

import json
import copy
import numbers
from pathlib import Path
from typing import Any

FORBIDDEN_KEYS = {"participant_key", "prolific_id", "responseid", "worker_id", "email", "raw_rows", "respondents"}
EMPIRICAL_MIN_CELL_N = 10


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
    if bundle.get("execution_mode") not in {"fixture", "benchmark", "empirical"}:
        raise ValueError("Unknown execution mode")
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(bundle, indent=2, sort_keys=True, allow_nan=False), encoding="utf-8")
    return destination


def apply_empirical_disclosure_control(bundle: dict[str, Any], minimum_n: int = EMPIRICAL_MIN_CELL_N) -> dict[str, Any]:
    """Block small empirical analyses and suppress small aggregate counts.

    This provisional k=10 rule is a technical floor, not a privacy approval.
    A human privacy reviewer must approve the policy before empirical mode.
    """
    if bundle.get("execution_mode") != "empirical":
        raise ValueError("Disclosure control applies only to empirical bundles")
    if minimum_n < 2:
        raise ValueError("Minimum disclosure cell size must be at least two")
    flow = bundle.get("sample_flow", {})
    if int(flow.get("n_eligible", 0)) < minimum_n:
        raise ValueError("Empirical output blocked: eligible sample is below the disclosure minimum")
    for outcome in ("paired_mourning", "paired_disappointment"):
        contrasts = bundle.get(outcome, {}).get("results", [])
        if len(contrasts) != 6 or any(int(row.get("n_paired", 0)) < minimum_n for row in contrasts):
            raise ValueError(f"Empirical output blocked: a {outcome} contrast is below the disclosure minimum")
    friedman = bundle.get("friedman_mourning", {})
    if int(friedman.get("n_complete_blocks", 0)) < minimum_n:
        raise ValueError("Empirical output blocked: Friedman complete-block sample is below the disclosure minimum")
    for key in ("secondary_frequency_model", "source_method_reference_port"):
        model = bundle.get(key, {})
        if int(model.get("n_participants", 0)) < minimum_n:
            raise ValueError(f"Empirical output blocked: {key} is below the disclosure minimum")

    output = copy.deepcopy(bundle)

    def suppress(value: Any) -> Any:
        if isinstance(value, dict):
            return {key: suppress(item) for key, item in value.items()}
        if isinstance(value, list):
            return [suppress(item) for item in value]
        if isinstance(value, numbers.Integral) and not isinstance(value, bool) and value < minimum_n:
            return f"<{minimum_n}"
        return value

    for section in ("sample_flow", "measurement_diagnostics"):
        if section in output:
            output[section] = suppress(output[section])
    output["disclosure_control"] = {"minimum_cell_n": minimum_n, "suppressed_count_marker": f"<{minimum_n}", "status": "provisional; requires privacy reviewer approval"}
    return output
