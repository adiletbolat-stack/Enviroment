"""Regression tests for retained historical request-processing utilities."""

import json

import pandas as pd
import pytest

import bench_rq2
import metrics
from benchmark_comparison import vectorized_author_level
from process_data import aggregate, process_file


def _run_record(idx, phase, latency_ns, variant="current", status="ok", **extra):
    return {
        "type": "run",
        "phase": phase,
        "idx": idx,
        "pair_id": idx,
        "variant": variant,
        "rps": None,
        "t_utc": f"2026-11-04T10:00:{idx % 60:02d}.123456+00:00",
        "t_mono_ns": idx * 1_000_000,
        "latency_ns": latency_ns,
        "status": status,
        "error_type": None,
        "error_msg": None,
        "in_final_metrics": phase == "measure",
        **extra,
    }


def test_vectorized_author_aggregation_matches_rowwise_baseline():
    rows = bench_rq2.make_input(seed=42, n_authors=30)

    assert vectorized_author_level(rows, min_words=100) == metrics.author_level(
        rows, min_words=100
    )


def test_warmup_is_filtered_and_failures_remain_in_error_rate(tmp_path):
    source = tmp_path / "input.jsonl"
    records = [
        {"type": "meta", "run_id": "test", "experiment": "unit"},
        _run_record(0, "warmup", 9_000_000_000),
        _run_record(0, "measure", 1_000_000),
        _run_record(1, "measure", 2_000_000),
        _run_record(
            2,
            "measure",
            5_000_000,
            status="error",
            error_type="TimeoutError",
        ),
        {"type": "summary", "n_measured": 3},
    ]
    source.write_text(
        "".join(json.dumps(record) + "\n" for record in records),
        encoding="utf-8",
    )

    summary, measurements, report = process_file(
        source,
        tmp_path / "processed",
        bootstrap_reps=100,
        seed=42,
    )

    assert len(measurements) == 3
    assert report["n_warmup"] == 1
    assert report["n_measure_after_warmup_filter"] == 3
    assert report["n_failed_measure_requests"] == 1
    assert report["error_rate_pct"] == pytest.approx(100 / 3)
    assert report["error_guardrail_passed"] is False
    pooled = summary.loc[summary["rps"].astype(str).eq("pooled")].iloc[0]
    assert pooled["n_requests"] == 3
    assert pooled["n_errors"] == 1
    assert pooled["latency_p50_ms"] == pytest.approx(1.5)


def test_bootstrap_intervals_are_reproducible_for_paired_comparison():
    rows = []
    baseline = [3.0, 4.0, 5.0, 6.0]
    proposed = [1.5, 2.0, 2.5, 3.0]
    for pair_id, (base_ms, proposed_ms) in enumerate(zip(baseline, proposed)):
        rows.append(
            {
                "pair_id": pair_id,
                "variant": "baseline_naive",
                "phase": "measure",
                "status": "ok",
                "latency_ms": base_ms,
            }
        )
        rows.append(
            {
                "pair_id": pair_id,
                "variant": "proposed_vectorized",
                "phase": "measure",
                "status": "ok",
                "latency_ms": proposed_ms,
            }
        )

    first = aggregate(pd.DataFrame(rows), bootstrap_reps=500, seed=42)
    second = aggregate(pd.DataFrame(rows), bootstrap_reps=500, seed=42)
    proposed_row = first.loc[
        first["variant"].eq("proposed_vectorized")
        & first["rps"].astype(str).eq("pooled")
    ].iloc[0]
    repeated_row = second.loc[
        second["variant"].eq("proposed_vectorized")
        & second["rps"].astype(str).eq("pooled")
    ].iloc[0]

    assert proposed_row["speedup_vs_baseline"] == 2.0
    assert proposed_row["speedup_ci95_low"] == repeated_row["speedup_ci95_low"]
    assert proposed_row["speedup_ci95_high"] == repeated_row["speedup_ci95_high"]
