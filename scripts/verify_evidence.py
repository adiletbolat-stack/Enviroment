"""Verify publication-safe evidence and optionally regenerate its figures."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "evidence" / "empirical" / "manifest.json"
BUNDLE = ROOT / "evidence" / "empirical" / "metadata" / "aggregate_result_bundle.json"
TOLERANCE = 1e-12


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _require_close(actual: Any, expected: Any, context: str) -> None:
    try:
        left, right = float(actual), float(expected)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Non-numeric aggregate value in {context}") from exc
    if not math.isfinite(left) or not math.isfinite(right) or not math.isclose(
        left, right, rel_tol=TOLERANCE, abs_tol=TOLERANCE,
    ):
        raise ValueError(f"Aggregate mismatch in {context}: {left} != {right}")


def verify_manifest() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        raise ValueError("Evidence manifest has no artifact entries")
    root = ROOT.resolve()
    for item in artifacts:
        relative = Path(item["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unsafe path in evidence manifest: {relative}")
        artifact = (root / relative).resolve()
        if root not in artifact.parents:
            raise ValueError(f"Evidence path escapes repository: {relative}")
        if not artifact.is_file():
            raise ValueError(f"Missing evidence artifact: {relative}")
        if sha256(artifact).lower() != str(item.get("sha256", "")).lower():
            raise ValueError(f"Checksum mismatch: {relative}")
    return len(artifacts)


def verify_aggregate_consistency() -> dict[str, int]:
    """Cross-check public CSV tables against the disclosure-controlled bundle."""
    bundle = json.loads(BUNDLE.read_text(encoding="utf-8-sig"))
    descriptions = _read_csv(ROOT / "evidence/empirical/tables/descriptive_statistics.csv")
    contrasts = _read_csv(ROOT / "evidence/empirical/tables/paired_contrasts.csv")
    sensitivity = _read_csv(ROOT / "evidence/empirical/tables/bootstrap_sensitivity.csv")
    missingness = _read_csv(ROOT / "evidence/empirical/tables/missingness_sensitivity.csv")

    if len(descriptions) != 7 or len(contrasts) != 6 or len(sensitivity) != 54:
        raise ValueError("Unexpected row count in canonical aggregate tables")
    condition_bundles = bundle["condition_descriptives"]["conditions"]
    for row in descriptions:
        expected = condition_bundles.get(row["condition"])
        if expected is None:
            raise ValueError(f"Missing condition in aggregate bundle: {row['condition']}")
        for field in ("mean", "median", "sd", "iqr", "minimum", "maximum"):
            _require_close(row[field], expected[field], f"{row['condition']}.{field}")
        interval = json.loads(row["bootstrap_percentile_ci95"])
        for index, value in enumerate(interval):
            _require_close(value, expected["bootstrap_percentile_ci95"][index], f"{row['condition']}.bootstrap_ci[{index}]")

    contrast_bundles = {row["condition"]: row for row in bundle["paired_mourning"]["results"]}
    for row in contrasts:
        expected = contrast_bundles.get(row["condition"])
        if expected is None:
            raise ValueError(f"Missing paired contrast in aggregate bundle: {row['condition']}")
        for field in ("mean_difference_ai_minus_condition", "paired_t_p", "holm_adjusted_p", "cohen_dz"):
            _require_close(row[field], expected[field], f"{row['condition']}.{field}")
        for field in ("paired_t_ci95", "bootstrap_percentile_ci95"):
            observed = json.loads(row[field])
            for index, value in enumerate(observed):
                _require_close(value, expected[field][index], f"{row['condition']}.{field}[{index}]")

    sensitivity_bundles = bundle["robustness"]["bootstrap_settings"]
    observed_settings = {(row["setting"], row["condition"]): row for row in sensitivity}
    for setting, conditions in sensitivity_bundles.items():
        for condition, expected in conditions.items():
            row = observed_settings.get((setting, condition))
            if row is None:
                raise ValueError(f"Missing sensitivity result: {setting}/{condition}")
            _require_close(row["mean_difference_ai_minus_condition"], expected["mean_difference_ai_minus_condition"], f"{setting}/{condition}.mean")
            interval = json.loads(row["bootstrap_percentile_ci95"])
            for index, value in enumerate(interval):
                _require_close(value, expected["bootstrap_percentile_ci95"][index], f"{setting}/{condition}.ci[{index}]")
    if len(observed_settings) != 54:
        raise ValueError("Sensitivity table contains unexpected or duplicate keys")

    status = bundle.get("missingness_reporting", {}).get("status")
    if not status or any(row.get("comparison_status") != status for row in missingness):
        raise ValueError("Missingness sensitivity status is absent or inconsistent")
    interpretation = bundle["missingness_reporting"].get("interpretation", "")
    if not interpretation or any(row.get("interpretation") != interpretation for row in missingness):
        raise ValueError("Missingness sensitivity interpretation is absent or inconsistent")

    return {"descriptive_summaries": len(descriptions), "paired_contrasts": len(contrasts), "sensitivity_combinations": len(sensitivity)}


def regenerate_figures(output_dir: Path) -> list[Path]:
    """Regenerate aggregate figures without loading respondent-level data."""
    sys.path.insert(0, str(ROOT))
    from src.reporting.research_figures import (
        condition_summary_figure,
        paired_contrast_forest_figure,
        robustness_comparison_figure,
    )

    bundle = json.loads(BUNDLE.read_text(encoding="utf-8-sig"))
    paths: list[Path] = []
    paths.extend(condition_summary_figure(bundle["condition_descriptives"], output_dir, synthetic=False))
    paths.extend(paired_contrast_forest_figure(bundle["paired_mourning"], output_dir, synthetic=False))
    paths.extend(robustness_comparison_figure(bundle["robustness"], output_dir, synthetic=False))
    return paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regenerate-figures", action="store_true", help="Regenerate the three aggregate figures from the published result bundle")
    parser.add_argument(
        "--figure-output-dir", type=Path,
        default=ROOT / "results" / "public_verification" / "figures",
        help="Output directory for regenerated figures (default: ignored results/public_verification/figures)",
    )
    args = parser.parse_args(argv)
    try:
        artifact_count = verify_manifest()
        consistency = verify_aggregate_consistency()
        print(f"Verified {artifact_count} aggregate evidence artifacts; all SHA-256 checksums match.")
        print(
            "Aggregate tables match the disclosure-controlled bundle: "
            f"{consistency['descriptive_summaries']} descriptive summaries, "
            f"{consistency['paired_contrasts']} paired contrasts, and "
            f"{consistency['sensitivity_combinations']} sensitivity combinations."
        )
        if args.regenerate_figures:
            paths = regenerate_figures(args.figure_output_dir)
            print(f"Regenerated {len(paths)} figures from aggregate evidence in {args.figure_output_dir}.")
        return 0
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        print(f"Public evidence verification failed: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
