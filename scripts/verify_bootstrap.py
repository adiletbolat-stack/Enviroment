"""Check archived aggregates or independently reconstruct fresh paired summaries."""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KEY = ["participants", "bootstrap_replicates"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(profile, run=None):
    quick = profile == "quick"
    pairs, warmups = (4, 1) if quick else (100, 20)
    grid = set(itertools.product([100, 500] if quick else [100, 500, 1000, 5000],
                                 [1000] if quick else [1000, 5000, 10000]))
    folder = (run / "stage5/tables" if run else
              ROOT / "reports/ieee/stage6_bootstrap/evidence")

    def table(name):
        frame = pd.read_csv(folder / (name + ".csv")).set_index(KEY, verify_integrity=True)
        require(set(frame.index) == grid, f"Unexpected grid in {name}")
        require(frame.data_status.eq("fabricated benchmark workload").all(), name)
        require(np.isfinite(frame.select_dtypes("number")).all().all(), name)
        return frame.sort_index()

    timing = table("benchmark_comparison")
    memory = table("memory_comparison")
    errors = table("numerical_equivalence")
    require(timing.measured_pairs.eq(pairs).all() and errors.measured_pairs.eq(pairs).all()
            and timing.warmups_per_implementation.eq(warmups).all(), "Run counts")
    require(timing.max_abs_equivalence_error.equals(errors.max_abs_equivalence_error)
            and errors.max_abs_equivalence_error.between(0, 1e-12).all(), "Equivalence")
    require((timing.paired_speedup_ci95_low > 0).all() and
            (timing.paired_speedup_ci95_high >= timing.paired_speedup_ci95_low).all(), "CI")
    for method in ("sequential", "vectorized"):
        peak = memory[method + "_peak_process_rss_mib"]
        require((peak > 0).all() and memory[method + "_additional_rss_mib"].between(0, peak).all(),
                "Invalid RSS")
        require((timing[method + "_median_ms"] > 0).all() and
                (timing[method + "_p95_ms"] >= timing[method + "_median_ms"]).all(), "Latency")
    if run:
        logs = run / "benchmark"
        raw = pd.read_csv(logs / "paired_timings.csv", float_precision="round_trip")
        bundle = json.loads((logs / "result_bundle.json").read_text(encoding="utf-8"))
        require(bundle["random_seeds"]["benchmark"] == 42 and bundle["environment"], "Provenance")
        summaries = pd.DataFrame(bundle["benchmark"]).set_index(KEY, verify_integrity=True)
        require(set(summaries.index) == grid and len(raw) == pairs * len(grid), "Log size")
        for n, b in sorted(grid):
            group = raw[(raw.participants == n) & (raw.bootstrap_replicates == b)]
            require(group.seed.tolist() == list(range(100042, 100042 + pairs)), "Pair seeds")
            row = timing.loc[n, b]
            summary = summaries.loc[n, b]
            for method in ("sequential", "vectorized"):
                require(group["first"].eq(method).sum() == pairs // 2, "Order imbalance")
                times = group[method + "_seconds"]
                require((times > 0).all() and np.isfinite(times).all(), "Invalid duration")
                q1, median, q3, p95 = np.percentile(times, [25, 50, 75, 95])
                for metric, value in (("median", median), ("iqr", q3 - q1), ("p95", p95)):
                    key = method + "_" + metric
                    np.testing.assert_allclose([row[key + "_ms"] / 1000, summary[key + "_seconds"]],
                                               value, rtol=1e-9, atol=1e-14)
                rss = summary["memory_" + method]
                peak = rss["peak_process_rss_bytes"]
                delta = max(0, peak - rss["baseline_rss_bytes"])
                np.testing.assert_allclose(memory.loc[n, b][method + "_peak_process_rss_mib"], peak / 2**20)
                np.testing.assert_allclose(memory.loc[n, b][method + "_additional_rss_mib"], delta / 2**20)
            ratios = (group.sequential_seconds / group.vectorized_seconds).to_numpy()
            draws = np.random.default_rng(42 + n + b).choice(ratios, (10000, pairs))
            bounds = np.percentile(np.median(draws, axis=1), [2.5, 97.5])
            np.testing.assert_allclose([row.paired_speedup_ci95_low, row.paired_speedup_ci95_high], bounds)
            np.testing.assert_allclose(row.paired_speedup_median, np.median(ratios))
            require(group.max_abs_error.between(0, 1e-12).all(), "Pair mismatch")
            np.testing.assert_allclose(row.max_abs_equivalence_error, group.max_abs_error.max())
    speed = timing.paired_speedup_median
    print(f"{profile}: {len(grid)} scenarios, {pairs} pairs each, "
          f"max error {errors.max_abs_equivalence_error.max():.3g}, "
          f"speedup {speed.min():.3f} to {speed.max():.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("archive", "quick", "full"))
    parser.add_argument("run", type=Path, nargs="?")
    args = parser.parse_args()
    if (args.profile == "archive") != (args.run is None):
        parser.error("Supply a run directory only for quick or full")
    verify(args.profile, args.run)
