from pathlib import Path

from scripts.verify_evidence import (
    regenerate_figures,
    verify_aggregate_consistency,
    verify_manifest,
)


def test_public_evidence_checksums_and_aggregate_tables():
    assert verify_manifest() == 16
    assert verify_aggregate_consistency() == {
        "descriptive_summaries": 7,
        "paired_contrasts": 6,
        "sensitivity_combinations": 54,
    }


def test_public_figures_regenerate_from_aggregate_bundle(tmp_path: Path):
    figures = regenerate_figures(tmp_path / "figures")
    assert len(figures) == 6
    assert all(path.is_file() and path.stat().st_size > 0 for path in figures)
    assert {path.suffix for path in figures} == {".pdf", ".png"}
